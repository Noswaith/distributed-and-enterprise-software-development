# Kanban Board & Task Allocation

**Project:** [Distributed & Enterprise Software Development]  
**Group:** [43]  
**Last updated:** [2026-12-03]

## Kanban Board

|              To Do             |                   In Progress                  | In Review / Testing |                      Done                      |
|:------------------------------:|:----------------------------------------------:|:-------------------:|:----------------------------------------------:|
||                              |                     | Create the 1st Use Case Diagram via Camunda.io |
| |  Confirm Op BPMN matches executable BPMN  |                     |              Set up file structure             |
| | Traceability table                                               |                     |                 Set up CircleCI                |
|        |                                                |                     |         Create supporting presentation         |
|  |                                                |                     | Expand on processes within the initial diagram |
|                                |                                                |                     |                 i* Diagrams                    |
|                                |                                                |                     |                Mild Automation and Python Automation                 |
| | | | Write up LESP into git repo |
| | | | Test scenarios (each path inc. error) |
| | | Plan for task 1 integration into task 2 | 


**Workflow:** To Do → In Progress → In Review / Testing → Done.

- **To Do:** Agreed tasks not yet started.
- **In Progress:** Currently being worked on.
- **In Review / Testing:** Implemented but awaiting checks or feedback.
- **Done:** Reviewed/tested and completed.

## Task Allocation

| Task | Assigned Member | Priority | Status | Notes / Evidence |
|---|---|---|---|---|
| Complete diagram expansion | [Ori](https://github.com/Orion-Machin), [Clara](https://github.com/SifKitt) and [Aron](https://github.com/Noswaith) | High | Done | [Camunda BPMN Diagrams](../diagrams/) |
| Create supporting presentation | [Thomas](https://github.com/Werticus), [Obi](https://github.com/Obinnaya-Og) | Medium | Done | Presentation file (pending) |
| Maintain GitHub repository and documentation | [Aron](https://github.com/Noswaith) | Medium | Ongoing | Repository commits and documentation updates |
| Create File Structure + Wire in CircleCI | [Aron](https://github.com/Noswaith) | High | Done | [Application Folder](../application/)
| Create i* diagrams | [Ori](https://github.com/Orion-Machin), [Obi](https://github.com/Obinnaya-Og) | High | Done | |
| Mild Automation | [Aron](https://github.com/Noswaith) | Medium | Done | |
| Confirm Op BPMN matches executable BPMN | [Ori](https://github.com/Orion-Machin) | Low | Ongoing | |
| Traceability table | [Ori](https://github.com/Orion-Machin) | Medium | Ongoing | |
| LESP | [Thomas](https://github.com/Werticus) | Low | Done | |
| Heavy Automation | [Aron](https://github.com/Noswaith) | High | Done | |


## Sprint Listings
### Sprint 3:
From: 2026-10-30 - 2026-12-10
This sprint was focused around automation and finalising the form process, as well as testing it and the final pieces of paperwork. A lot of our operational quirks got squished as well as the python automation. We've now got several workers set up. Finalising would be the contribution matrix and formatting the testing table.

### Sprint 2:
From: 2026-10-29 - 2026-11-19.

During this sprint, we focused on making the i* diagram, and adding the appropriate forms. Unfortunately, due to some restrictions from UWE, we cannot hook up a proper python automation, so our primary focus was ensuring that everything ran smoothly on the Camunda side of things. While there's some teething problems, the Browse & Search catalogue and Product Listing entry is operational.

### Sprint 1:

From: 2026-10-22 to 2026-10-29.

For this sprint, we focused on sharpening up the pre-existing use case from the previous weeks by expanding on it via creating diagrams for each of the functions. 

**Update convention:** When a task changes status, move it on the Kanban board and update its row in the allocation table. Use GitHub Issue or pull request links where possible.
