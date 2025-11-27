# EduGrid Data Flow Diagrams (DFD)

This document contains the Data Flow Diagrams (DFD) for the EduGrid Timetable Scheduling System, covering Level 0, Level 1, and Level 2.

## Level 0 DFD (Context Diagram)

The Level 0 DFD represents the entire EduGrid system as a single process and shows its interaction with external entities.

![Level 0 DFD](/C:/Users/LavSarkari/.gemini/antigravity/brain/17c4021b-712c-4e51-adf1-989f5e1064e3/dfd_level_0_1763920196233.png)

### Mermaid Representation
```mermaid
graph TD
    %% Entities
    Admin[University Admin]
    HOD[Head of Department]
    Teacher[Teacher/Faculty]

    %% System
    System((EduGrid System))

    %% Flows - Admin
    Admin -->|Manage University & Departments| System
    Admin -->|Manage HOD Accounts| System
    System -->|University Analytics| Admin

    %% Flows - HOD
    HOD -->|Manage Faculty & Resources| System
    HOD -->|Define Curriculum| System
    HOD -->|Trigger Timetable Generation| System
    System -->|Generated Timetables| HOD
    System -->|Conflict Reports| HOD

    %% Flows - Teacher
    Teacher -->|View Personal Schedule| System
    Teacher -->|Update Profile| System
    System -->|Classroom Assignments| Teacher
```

## Level 1 DFD (System Overview)

The Level 1 DFD breaks down the system into its major functional modules.

![Level 1 DFD](/C:/Users/LavSarkari/.gemini/antigravity/brain/17c4021b-712c-4e51-adf1-989f5e1064e3/dfd_level_1_1763920232598.png)

### Mermaid Representation
```mermaid
graph TD
    %% Entities
    Admin[University Admin]
    HOD[Head of Department]
    Teacher[Teacher]

    %% Processes
    P1((1.0 Authentication))
    P2((2.0 University Mgmt))
    P3((3.0 Resource Mgmt))
    P4((4.0 Curriculum Mgmt))
    P5((5.0 Timetable Generation))
    P6((6.0 Reporting))

    %% Data Stores
    D1[(User DB)]
    D2[(University DB)]
    D3[(Resource DB)]
    D4[(Curriculum DB)]
    D5[(Timetable DB)]

    %% Flows - Auth
    Admin -->|Login/Credentials| P1
    HOD -->|Login/Credentials| P1
    Teacher -->|Login/Credentials| P1
    P1 <-->|Verify/Update| D1

    %% Flows - University Mgmt
    Admin -->|Create Depts/Courses| P2
    P2 <-->|Read/Write| D2

    %% Flows - Resource Mgmt
    HOD -->|Manage Rooms/Faculty/Batches| P3
    P3 <-->|Read/Write| D3
    P3 -->|Faculty Details| D1

    %% Flows - Curriculum Mgmt
    HOD -->|Map Subjects to Faculty| P4
    P4 <-->|Read/Write| D4
    P4 -->|Verify Resources| D3

    %% Flows - Timetable Generation
    HOD -->|Generate| P5
    P5 -->|Fetch Constraints| D3
    P5 -->|Fetch Requirements| D4
    P5 -->|Save Schedule| D5

    %% Flows - Reporting
    Teacher -->|Request Schedule| P6
    HOD -->|View Reports| P6
    Admin -->|View Analytics| P6
    P6 -->|Read| D5
    P6 -->|Read| D3
```

## Level 2 DFD (Timetable Generation Process)

The Level 2 DFD details the "Timetable Generation" process (Process 5.0 from Level 1), which is the core complex logic of the system.

![Level 2 DFD](/C:/Users/LavSarkari/.gemini/antigravity/brain/17c4021b-712c-4e51-adf1-989f5e1064e3/dfd_level_2_1763920264218.png)

### Mermaid Representation
```mermaid
graph TD
    %% External Trigger
    HOD[Head of Department]

    %% Sub-Processes
    P5_1((5.1 Fetch Data & Constraints))
    P5_2((5.2 Prioritize Items))
    P5_3((5.3 Allocate Slots))
    P5_4((5.4 Detect Conflicts))
    P5_5((5.5 Store Timetable))

    %% Data Stores
    D3[(Resource DB)]
    D4[(Curriculum DB)]
    D5[(Timetable DB)]

    %% Flows
    HOD -->|Start Generation| P5_1
    
    P5_1 <-->|Get Rooms/Faculty/Batches| D3
    P5_1 <-->|Get Subject Mappings| D4
    
    P5_1 -->|Raw Curriculum Items| P5_2
    
    P5_2 -->|Priority Queue (Special > Lab > Theory)| P5_3
    
    P5_3 -->|Proposed Slot| P5_4
    
    P5_4 -->|Conflict Found (Backtrack)| P5_3
    P5_4 -->|No Conflict (Confirm)| P5_5
    
    P5_5 -->|Save Final Schedule| D5
    P5_5 -->|Generation Complete| HOD
```
