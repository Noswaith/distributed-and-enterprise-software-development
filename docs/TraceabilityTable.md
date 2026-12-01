Key:
P: Producer 
M: Marketplace
C: Customer
O: Organic Certification Provider


| i* goal/dependency                 | Strategic BPMN process | Operational BPMN element | Implementation |
|--------------------|------------------------|--------------------------|----------------|
| Availability updated automatically: P->M (Goal) | Manage Products                            | Service tasks 'Set product AVAILABLE/UNAVAILABLE for new orders' |                |
| Product published: P->M (Goal)                  | Manage Products                            | Send task 'Publish product'                                      |                |
| Product details validated: P->M (Goal)          | Manage Products                            | Service task 'Validate required data'                            |                |
| Producer submits product: P                     | Manage Products                            | Start event 'Submit Product'                         |                |
| Accurate product information: C->P (Softgoal)   | Manage Products & Manage Quality Incidents | Service task 'Validate Required Data'                         |                |
| Update product quantity / Seasonality : P       | Manage Products                            | Service task 'Record stock or seasonal availability update'      |                |
| Certification verified: M->O (Goal)             | Manage Products                            | Send task 'Request Organic Verification'                         |                |
|                    |                        |                          |                |
