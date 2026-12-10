
# Sprint 3 Plan
### Distributed & Enterprise Software Development

## Bristol Regional Food Network Digital Marketplace

### 1. Sprint Objective

Complete, integrate and demonstrate both major functionalities of the BRFN Digital Marketplace by implementing executable Camunda processes, integrating user tasks and service tasks, testing business logic and ensuring consistency across the project's models and implementation.

### 2. Sprint Details

- **Sprint:** Sprint 3
- **Start Date:** 23 November 2026
- **Sprint Review:** 9 December 2026
- **Submission Deadline:** 10 December 2026, 14:00
- **Group:** Group 49

### 3. Planned Tasks

| ID | Task | Priority | Owner | Expected Outcome | Status |
|---|---|---|---|---|---|
| BRFN-010 | Complete executable Camunda process for Functionality 1 | High | Hassan | Multi-Vendor Trading, Payment and Settlement process deployed and executable in Camunda. | In Progress |
| BRFN-011 | Complete executable Camunda process for Functionality 2 | High | Arman, Yusuf | Food Safety Quality Incident Management and Traceability process deployed and executable in Camunda. | Completed – Yusuf deployed and executed Functionality 2 |
| BRFN-012 | Implement and integrate Camunda Forms and user tasks | High | Hassan, Arman, Yusuf | Forms support the required user interactions within both operational processes. | Functionality 2 forms integrated by Yusuf; Functionality 1 not verified |
| BRFN-013 | Implement service tasks and automated business logic | High | Hassan, Arman, Yusuf | Automated activities implemented and connected to the relevant BPMN service tasks. | In Progress – Yusuf implemented Python business logic and workers for Functionality 2 |
| BRFN-014 | Integrate process variables and data flows | High | Group | Process variables and data are correctly passed between activities and processes. | In Progress – Yusuf integrated Functionality 2 variables and message correlation |
| BRFN-015 | Implement alternative and exception flows | High | Group | Alternative outcomes and exception-handling routes are implemented and tested where applicable. | In Progress – Yusuf tested confirmed incident route; alternative route not verified |
| BRFN-016 | Test end-to-end process execution | High | Group | Both operational processes successfully execute in Camunda, including relevant decision and exception paths. | In Progress – Yusuf demonstrated Functionality 2 end-to-end |
| BRFN-017 | Review consistency across project models and implementation | Medium | Group | i* models, strategic BPMN, operational BPMN and executable implementations remain consistent. | Not Started |
| BRFN-018 | Review legal, ethical, social and professional considerations | Medium | Feras | Relevant considerations are documented and addressed within the project. | Not Started |
| BRFN-019 | Finalise and audit the project repository | Medium | Yusuf | GitHub repository contains organised source code, BPMN files, forms, tests, documentation and contribution evidence. | In Progress – source, forms, tests and evidence uploaded; final BPMN and README to verify |
| BRFN-020 | Prepare final integration and in-class demonstration | High | Group | Both functionalities are integrated and ready to be demonstrated. | In Progress – Yusuf demonstrated Functionality 2 locally |

### 4. Deliverables

By the end of Sprint 3, the group aims to have:

- Completed end-to-end execution of both operational processes in Camunda.
- Effective Camunda Forms and user interactions.
- Implemented service tasks and automated business logic.
- Integrated services, interfaces and process components.
- Working process variables and data flows.
- Implemented alternative and exception flows where applicable.
- Demonstrated interaction with relevant users, components and external services.
- Consistency between the i* models, strategic BPMN, operational BPMN and executable implementation.
- Task 1 components prepared for integration into Task 2.
- Relevant legal, ethical, social and professional considerations addressed.
- A complete and auditable GitHub repository.

### 5. Risks

- **Integration:** Separately developed functionalities and components may require additional work to integrate successfully.
- **Execution:** BPMN processes may encounter deployment or execution errors within Camunda.
- **Worker implementation:** Python workers and other service-task implementations must correctly match their corresponding BPMN activities.
- **Data consistency:** Process variables must be correctly defined and passed between tasks.
- **Exception handling:** Alternative process routes must be tested to ensure that unsuccessful outcomes are handled appropriately.
- **Testing:** Both functionalities must be tested end-to-end before the final demonstration.
- **Group coordination:** Members must communicate progress, complete allocated responsibilities and raise blockers early.
- **Version control:** Changes must be committed regularly, with the repository kept organised and accessible.

### 6. Progress Review

- **Completed work:** Yusuf implemented Python business logic and Camunda job workers, configured three food safety forms, integrated service tasks, process variables and message correlation, configured Camunda 8.9 locally, and deployed and executed Functionality 2. All four participant processes completed successfully on the confirmed incident route, with ten completed worker jobs. Yusuf also contributed automated tests and uploaded source code, forms, tests and seven evidence screenshots to GitHub.
- **Outstanding work:** Yusuf to verify that the final executable Camunda 8 BPMN is committed, complete setup instructions and test the alternative stock restoration route. Other group tasks remain subject to confirmation.
- **Risks encountered:** Yusuf encountered unavailable Camunda Cloud trial clusters, model version compatibility and form deployment issues. These were resolved for the demonstrated workflow using a local Camunda 8.9 environment.
- **Next actions:** Yusuf to verify the final BPMN and README in GitHub and capture evidence of the alternative route if time permits. Remaining group actions to be updated following group discussions.

### 7. Sprint Review Notes

To be completed following the sprint review, recording the completed functionality, end-to-end execution demonstrated, feedback received, outstanding issues and actions required before final submission.
