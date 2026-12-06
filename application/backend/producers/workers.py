"""Camunda SDK adapters for product listing and inventory updates."""
import asyncio
from pathlib import Path
from camunda_orchestration_sdk import CamundaAsyncClient, ConnectedJobContext, WorkerConfig
from logic import handle
import inventory_logic
import catalogue_logic

DB_PATH = Path(__file__).resolve().parent / 'products.sqlite3'


async def execute(job: ConnectedJobContext, job_type: str) -> dict:
    variables = job.variables.to_dict()
    # Move synchronous SQLite work off the asyncio event loop.
    if job_type in catalogue_logic.JOB_TYPES:
        result = await asyncio.to_thread(catalogue_logic.handle, job_type, variables, DB_PATH)
    elif job_type in inventory_logic.JOB_TYPES:
        result = await asyncio.to_thread(inventory_logic.handle, job_type, variables, DB_PATH)
    else:
        result = await asyncio.to_thread(
            handle, job_type, variables, str(job.process_instance_key), DB_PATH
        )
    job.log.info(f'Handled {job_type}')
    # The SDK completes the job and returns these variables to Camunda.
    return result


async def validate_product(job: ConnectedJobContext) -> dict:
    return await execute(job, 's2-validate-product')


async def verify_organic(job: ConnectedJobContext) -> dict:
    return await execute(job, 's2-verify-organic')


async def publish_product(job: ConnectedJobContext) -> dict:
    return await execute(job, 's2-publish-product')


async def record_pending(job: ConnectedJobContext) -> dict:
    return await execute(job, 's2-record-pending')


async def record_inventory_update(job: ConnectedJobContext) -> dict:
    return await execute(job, "record-inventory-update")


async def set_product_available(job: ConnectedJobContext) -> dict:
    return await execute(job, "set-product-available")


async def set_product_unavailable(job: ConnectedJobContext) -> dict:
    return await execute(job, "set-product-unavailable")


WORKERS = {
    "record-inventory-update": record_inventory_update,
    "set-product-available": set_product_available,
    "set-product-unavailable": set_product_unavailable,
    's2-validate-product': validate_product,
    's2-verify-organic': verify_organic,
    's2-publish-product': publish_product,
    's2-record-pending': record_pending,
}


def catalogue_callback(job_type):
    async def callback(job: ConnectedJobContext) -> dict:
        return await execute(job, job_type)
    return callback


WORKERS.update({name: catalogue_callback(name) for name in catalogue_logic.JOB_TYPES})


def register_workers(client: CamundaAsyncClient) -> None:
    for job_type, callback in WORKERS.items():
        client.create_job_worker(
            config=WorkerConfig(
                job_type=f'g43-{job_type}',
                job_timeout_milliseconds=30_000,
                max_concurrent_jobs=1,
                worker_name=f'g43-producer-{job_type}',
            ),
            callback=callback,
            execution_strategy='async',
        )
