export type UserRole = 'admin' | 'teacher' | 'student' | 'ta'

export interface User {
  id: number
  username: string
  full_name?: string | null
  email?: string | null
  student_id?: string | null
  employee_id?: string | null
  role: UserRole
  is_active: boolean
  created_at: string
  updated_at: string
  last_seen_at?: string | null
  classroom_ids?: number[]
}

export interface Course {
  id: number
  name: string
  term: string
  description?: string | null
  created_at: string
}

export interface CourseWeek {
  id: number
  course_id: number
  week_no: number
  title?: string | null
  status: string
  open_at?: string | null
  close_at?: string | null
  created_at: string
}

export interface Material {
  id: number
  week_id: number
  title: string
  description_md?: string | null
  file_path?: string | null
  link_url?: string | null
  version: number
  uploaded_by_id: number
  created_at: string
}

export interface Assignment {
  id: number
  course_id: number
  week_id: number
  title: string
  description_md?: string | null
  due_at?: string | null
  max_score: number
  submit_limit?: number | null
  allowed_types: string
  allowed_size_bytes: number
  total_size_limit_bytes?: number | null
  llm_rubric?: string | null
  created_at: string
}

export interface SubmissionFile {
  id: number
  submission_id: number
  file_name: string
  file_path: string
  size_bytes: number
  checksum?: string | null
  mime_type?: string | null
  uploaded_at: string
}

export interface Grade {
  id: number
  submission_id: number
  grader_id: number
  score?: number | null
  feedback_md?: string | null
  graded_at: string
}

export interface Submission {
  id: number
  assignment_id: number
  student_id: number
  status: string
  comment?: string | null
  submitted_at: string
  version: number
  files: SubmissionFile[]
  grade?: Grade | null
  student?: User | null
  student_classroom_ids?: number[]
}

export interface Classroom {
  id: number
  name: string
  code: string
  created_at: string
  members?: number[]
}

export interface ClassroomDetail extends Classroom {
  members: number[]
  course_ids: number[]
}

export interface Notification {
  id: number
  user_id: number
  title: string
  message: string
  category: string
  status: 'pending' | 'sent' | 'read'
  payload?: Record<string, unknown> | null
  created_at: string
  sent_at?: string | null
  read_at?: string | null
}
