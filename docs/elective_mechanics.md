# Understanding Elective Groups (formerly "Baskets")

## The Concept: Parallel Scheduling
In a university timetable, elective subjects pose a unique challenge. Unlike core subjects where the entire batch sits in one room, electives split the batch into smaller groups based on student choice.

Since a student can only attend **one** class at a time, we group elective subjects that are meant to be options for the same set of students into a single **"Group"** (previously called a Basket).

## How it Works
Imagine you have a time slot: **Monday 9:00 AM**.

*   **Core Subject**: All 60 students are in Room 101 for "Data Structures".
*   **Elective Slot**: The batch is split.
    *   20 students go to Room 201 for **"AI"** (Group 1).
    *   20 students go to Room 202 for **"Web Dev"** (Group 1).
    *   20 students go to Room 203 for **"IoT"** (Group 1).

By assigning these 3 subjects to **Group 1**, you tell the scheduler:
> *"These 3 subjects must happen at the **exact same time**."*

This ensures that:
1.  They don't clash with each other (a student picks ONE, so they don't *need* to be at distinct times).
2.  They don't block multiple slots in the week, leaving room for other Core subjects.

## Key Rules
1.  **Same Group = Same Time**: All subjects with `Group ID: 1` will be scheduled in parallel.
2.  **Different Group = Different Time**: Subjects in `Group ID: 2` will be scheduled at a *different* time than Group 1. This allows a student to potentially take one subject from Group 1 AND one from Group 2.
3.  **Capacity Matters**: Since we split the batch, we need smaller rooms. The "Student Count" you enter helps the system pick a room that fits 20 students instead of the full 60.

## Example Scenario
**Batch**: CSE Year 3 (60 Students)

**Elective Group 1 (Monday 10 AM)**
*   Advanced Java (Cap: 20) -> Room A
*   Python Basics (Cap: 20) -> Room B
*   C++ (Cap: 20) -> Room C

**Elective Group 2 (Tuesday 2 PM)**
*   Machine Learning (Cap: 30) -> Lab 1
*   Cloud Computing (Cap: 30) -> Lab 2

This setup allows a student to take *Advanced Java* AND *Machine Learning*.
