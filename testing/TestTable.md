|No. | BPMN model | Test purpose              | Test name           | Test data | Desired result | Test results (pass/fail) |
|----|------------|---------------------------|---------------------|-----------|----------------|--------------------------|
| 1  | Use Case 1 | Product detail validation | `test_valid` | Valid details: "Apple", "Local apples", Fruit and vegetables, £1.20, qty 10, available 2026-01-01 to 2026-12-31, Demo Farm | Product details accepted |Pass|
| 2  | Use Case 1 | Product detail validation | `test_missing_name`          |Product name blank           | Error: detailsValid = false                                       | Pass |
| 3  | Use Case 1 | Product detail validation | `test_negative_price`        | Price -1                    | Error: detailsValid = false                                       | Pass |
| 4  | Use Case 1 | Product detail validation | `test_bad_quantity`          | Qty -1, 1.5, True, "NaN"    | Error: detailsValid = false for each                              | Pass |
| 5  | Use Case 1 | Product detail validation | `test_zero_stock_valid`      | Qty 0                       | Product details accepted                                          | Pass |
| 6  | Use Case 1 | Product detail validation | `test_bad_dates`             | availableFrom 2027-01-01 (after availableTo); availableFrom "bad" | Error: detailsValid = false | Pass |
| 7  | Use Case 1 | Organic claim validation  | `test_organic_requires_code` | Organic claimed, no certification code | Error: detailsValid = false                            | Pass |
| 8  | Use Case 1 | Organic claim validation  | `test_demo_verification`     | "DEMO-VALID"                | Status VERIFIED, product published with organic claim             | Pass |
| 9  | Use Case 1 | Organic claim validation  | `test_demo_verification`     | "DEMO-OFFLINE"              | Status UNAVAILABLE                                                | Pass |
| 10 | Use Case 1 | Organic claim validation  | `test_demo_verification`     | "wrong"                     | Status REJECTED                                                   | Pass |
| 11 | Use Case 1 | Organic claim validation  | `test_unverified_cannot_publish` | Organic claimed, code "wrong", publish attempted | Not published (ValueError), requested to reenter credentials | Pass |
| 12 | Use Case 1 | Organic claim validation  | `test_pending` (test_logic)  | Organic claimed, code "DEMO-OFFLINE", stored as pending| Status PENDING_VERIFICATION, not available | Pass |
| 13 | Use Case 1 | Publish listing           | `test_publish_retry`         | Valid listing, ID 123, stored twice | Same result both times, only 1 database row               | Pass |
| 14 | Use Case 1 | Publish listing           | `test_unavailable`           | Qty 0; availableTo 2026-11-30 (past)| Both stored as unavailable                                | Pass |
| 15 | Use Case 1 | Update stock count        | `test_json_and_columns`      | Set stock 20 -> 100         | Stock 100; still PUBLISHED, other details unchanged               | Pass |
| 16 | Use Case 1 | Update stock count        | `test_final_worker_uses_current_stock`| Set stock 100 -> 0 | Item unavailable                                                  | Pass |
| 17 | Use Case 1 | Update stock count        | `test_zero`                  | Set stock to 0              | Stock 0, item set as unavailable                                  | Pass |
| 18 | Use Case 1 | Update stock count        | `test_replenish`             | Set stock 0 -> 100          | Status available                                                  | Pass |
| 19 | Use Case 1 | Update stock count        | `test_repeat_update`         |Same update (stock 100) sent twice| Identical reults, stock set to 100                           | Pass |
| 20 | Use Case 1 | Update stock count        | `test_invalid_quantity`      |Qty -1; 1.5; True; "NaN"; 2^63| Error: inventoryValid = false, stock stays unchanged             | Pass |
| 21 | Use Case 1 | Update season dates       | `test_invalid_dates`         | availableFrom "bad"; 2028-01-01 (after availableTo) | Error: inventoryValid = false, whole update rejected (stock unchanged)| Pass |
| 22 | Use Case 1 | Update season dates       | `test_expired`               | availableTo 2026-11-30 (today 2026-12-06) | Out of season, item unavailable                     | Pass |
| 23 | Use Case 1 | Update season dates       | `test_future`                | availableFrom 2027-01-01    | Item unavailable                                                  | Pass |
| 24 | Use Case 1 | Update season dates       | `test_restore`               | Expired, then dates reset to 2026-01-01 to 2027-12-31 | Item available again                    | Pass |
| 25 | Use Case 1 | Update stock count        | `test_unknown_id`            | Product ID "missing"        | Error: inventoryValid = false                                     | Pass |
| 26 | Use Case 1 | Update stock count        | `test_pending` (test_inventory) | Update product pending organic verification | Error: inventoryValid = false, stays unavailable | Pass |
| 27 | Use Case 1 | Keyword search            | `test_search_case_insensitive`| search "APPLE"                               | 1 result (Apple), in stock                      | Pass |
| 28 | Use Case 1 | Browse by category        | `test_browse`                | category "Fruit and vegetables"               | Apple and Onion listed                          | Pass |
| 29 | Use Case 1 | Hide unverified products  | `test_pending_hidden`        | Search "strawberry" (pending verification)    | No results                                      | Pass |
| 30 | Use Case 1 | Out-of-stock handling     | `test_zero_stock`            | Search "Onion" (stock 0)                      | Result found flagged unavailable                | Pass |
| 31 | Use Case 1 | No matching products      | `test_no_matches`            | Search "Dragonfruit"                          | No results                                      | Pass |
| 32 | Use Case 1 | Empty search              | `test_empty_term`            | Search " "  (spaces only)                     | No results                                      | Pass |
| 33 | Use Case 1 | Browse by category        | `test_other_category`        | Category "Other"                              | Jam listed                                      | Pass |
| 34 | Use Case 1 | Catalogue shows updated stock | `test_updated_stock`     | Apple stock set to 100, search "apple"        | Result shows stock 100                          | Pass |
| 35 | Use Case 1 | Catalogue respects season | `test_expired_season`        | Apple availableTo 2026-11-30, search "apple"  | Not in stock                                    | Pass |
| 36 | Use Case 1 | Catalogue unavailable     | `test_missing_database`      | Database file missing                         | Error: catalogueOk = false, no new database created, next step also fails | Pass |
| 37 | Use Case 1 | Invalid search input      | `test_sql_literal`           | Search "' OR 1=1 --"                          | No results, treated as plain text               | Pass |
| 38 | Use Case 1 | Sales rules               | `test_price_unchanged`       | Search "apple"                                | Sales price equals list price (£1.20)           | Pass |