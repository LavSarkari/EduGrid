export interface DocSection {
    id: string;
    title: string;
    role?: 'admin' | 'university_admin' | 'hod' | 'teacher' | 'all';
    content: string;
}

export const docsData: DocSection[] = [
    {
        id: 'intro',
        title: 'Introduction',
        role: 'all',
        content: `EduGrid is a smart timetable scheduling system that uses an advanced Priority Queue Algorithm to generate conflict-free timetables. It simplifies the complex process of academic scheduling for universities and colleges.`
    },
    {
        id: 'getting-started',
        title: 'Getting Started',
        role: 'all',
        content: `To get started, log in with your credentials. Supported browsers include the latest versions of Chrome, Firefox, Edge, and Safari.`
    },
    {
        id: 'sys-admin',
        title: 'System Administrator Guide',
        role: 'admin',
        content: `As a System Admin, you are responsible for onboarding universities and registering University Admins.
    
    IMPORTANT: University Admins cannot self-register. You must create their accounts manually.`
    },
    {
        id: 'uni-admin',
        title: 'University Administrator Guide',
        role: 'university_admin',
        content: `Your role involves managing the university's academic structure.

**1. Managing Courses**
- Navigate to **Courses Management** to add new courses (e.g., B.Tech, M.Sc).
- You can **Edit** or **Delete** courses using the icons on the course cards.
- **Note**: Deleting a course will also remove all associated departments.

**2. Managing Departments**
- Navigate to **Departments Management** to add departments (e.g., CSE, Mechanical).
- **Crucial Step**: You must link each department to a specific Course.
- You can **Edit** or **Delete** departments here.

**3. Assigning HoDs**
- Navigate to **HoD Management**.
- Create an account for a Head of Department (HoD).
- **Assignment**: After creating an HoD, you MUST assign them to a Department. This grants them access to manage that specific department's timetable.

**4. Hierarchy Overview**
- **University** -> **Course** -> **Department** -> **HoD**
- Ensure this hierarchy is maintained for the system to function correctly.

**Registration Note**: If you need to register a new University Admin, please contact the System Administrator at mail@lavsarkari.me.`
    },
    {
        id: 'hod',
        title: 'HOD Guide',
        role: 'hod',
        content: `Heads of Departments are the primary users for timetable generation.
    
    1. **Onboarding**: Setup departments, faculty, and curriculum.
    2. **Generate**: Select batch/semester and generate timetables.
    3. **Master Schedule**: View aggregated schedules.`
    },
    {
        id: 'teacher',
        title: 'Teacher Guide',
        role: 'teacher',
        content: `Teachers can view and manage their schedules.
    
    - **My Timetables**: View your weekly schedule.
    - **Download**: Get a PDF of your schedule via the 'Quick Actions' on the dashboard.`
    },
    {
        id: 'support',
        title: 'Support',
        role: 'all',
        content: `For technical support or account issues, please contact: mail@lavsarkari.me`
    }
];
