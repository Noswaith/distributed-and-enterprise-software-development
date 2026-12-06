"""Start the SaaS job workers, or check the API without activating jobs."""
import argparse
import asyncio
import os
from pathlib import Path
from urllib.parse import urlsplit
from dotenv import load_dotenv
from camunda_orchestration_sdk import CamundaAsyncClient
from workers import register_workers


def load_configuration() -> None:
    load_dotenv(Path(__file__).resolve().parent / '.env')
    # Map alternate names from the downloadable SaaS environment file.
    for target, source in (
        ('CAMUNDA_REST_ADDRESS', 'ZEEBE_REST_ADDRESS'),
        ('CAMUNDA_CLIENT_ID', 'ZEEBE_CLIENT_ID'),
        ('CAMUNDA_CLIENT_SECRET', 'ZEEBE_CLIENT_SECRET'),
        ('CAMUNDA_OAUTH_URL', 'ZEEBE_AUTHORIZATION_SERVER_URL'),
        ('CAMUNDA_TOKEN_AUDIENCE', 'ZEEBE_TOKEN_AUDIENCE'),
    ):
        if not os.getenv(target) and os.getenv(source):
            os.environ[target] = os.environ[source]
    required = ('CAMUNDA_REST_ADDRESS', 'CAMUNDA_CLIENT_ID', 'CAMUNDA_CLIENT_SECRET')
    missing = [key for key in required if not os.getenv(key, '').strip()]
    if missing:
        raise SystemExit('Missing settings: ' + ', '.join(missing))
    if os.getenv('CAMUNDA_AUTH_STRATEGY', 'OAUTH').upper() != 'OAUTH':
        raise SystemExit('This starter is configured for SaaS OAuth only.')
    os.environ['CAMUNDA_AUTH_STRATEGY'] = 'OAUTH'
    for key in ('CAMUNDA_REST_ADDRESS', 'CAMUNDA_OAUTH_URL'):
        value = os.getenv(key)
        if value and (urlsplit(value).scheme != 'https' or not urlsplit(value).hostname):
            raise SystemExit(f'{key} must be a valid HTTPS URL.')
    os.environ['CAMUNDA_TOKEN_DISK_CACHE_DISABLE'] = 'true'


async def main(check: bool) -> None:
    load_configuration()
    async with CamundaAsyncClient() as client:
        if check:
            await client.get_topology()
            print('Camunda topology reachable (authentication and topology permission OK).')
            return
        register_workers(client)
        print('Workers registered. Waiting for Camunda jobs...')
        await client.run_workers()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Read topology only; do not activate jobs')
    args = parser.parse_args()
    try:
        asyncio.run(main(args.check))
    except KeyboardInterrupt:
        print('Worker stopped.')
