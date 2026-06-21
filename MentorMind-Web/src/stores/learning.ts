import { defineStore } from 'pinia'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1'

type User = {
  id: string
  email: string
  display_name: string | null
  preferred_learning_style: string
}

type KnowledgeNode = {
  id: string
  title: string
  status: string
  mastery_level: number
  sort_order: number
}

type Topic = {
  id: string
  title: string
  goal: string | null
  status: string
  mastery_level: number
  confidence_score: number
  completion_percentage: number
  nodes: KnowledgeNode[]
}

type Dashboard = {
  active_topics: number
  average_completion: number
  current_streak: number
  recommended_lesson: string | null
  weak_areas: string[]
  strengths: string[]
  topics: Topic[]
}

type Resource = {
  id: string
  title: string
  url: string
  provider: string
  resource_type: string
  quality_rank: number
  reason: string
  status: string
}

type Lesson = {
  id: string
  title: string
  content_markdown: string
  diagram_mermaid: string | null
}

type QuizQuestion = {
  id: string
  prompt: string
  choices: string[]
  answer: string
  explanation: string
}

type Flashcard = {
  id: string
  question: string
  answer: string
  review_count: number
  success_rate: number
}

type StudyPlan = {
  id: string
  title: string
  milestones_json: string
}

export const useLearningStore = defineStore('learning', {
  state: () => ({
    token: localStorage.getItem('mentormind_token'),
    user: null as User | null,
    dashboard: null as Dashboard | null,
    selectedTopicId: '',
    resources: [] as Resource[],
    lesson: null as Lesson | null,
    quiz: [] as QuizQuestion[],
    flashcards: [] as Flashcard[],
    studyPlan: null as StudyPlan | null,
    tutorAnswer: '',
    tutorDiagram: null as string | null,
    ragResults: [] as { content: string }[],
    uploadStatus: '',
    memorySummary: null as {
      strengths: string[]
      weak_areas: string[]
      recent_activity: string[]
      next_recommendations: string[]
    } | null,
    loading: false,
    error: '',
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
    topics: (state) => state.dashboard?.topics ?? [],
    selectedTopic: (state) => state.dashboard?.topics.find((topic) => topic.id === state.selectedTopicId) ?? null,
    metrics: (state) => ({
      activeTopics: state.dashboard?.active_topics ?? 0,
      averageCompletion: state.dashboard?.average_completion ?? 0,
      currentStreak: state.dashboard?.current_streak ?? 0,
      weakAreas: state.dashboard?.weak_areas.length ?? 0,
    }),
    knowledgeNodes: (state) => {
      const topic = state.dashboard?.topics.find((item) => item.id === state.selectedTopicId) ?? state.dashboard?.topics[0]
      return (
        topic?.nodes.map((node) => ({
          label: node.title,
          status: node.status.replace('_', ' '),
          state:
            node.status === 'completed'
              ? 'done'
              : node.status === 'in_progress'
                ? 'current'
                : 'todo',
        })) ?? []
      )
    },
  },
  actions: {
    async requestMagicLink(email: string) {
      const requested = await this.api<{ dev_magic_link: string | null }>('/auth/magic-link', {
        method: 'POST',
        body: JSON.stringify({ email }),
      })
      const token = requested.dev_magic_link?.split('token=')[1]
      if (!token) {
        throw new Error('Magic link sent. Open it from your email to finish sign-in.')
      }
      await this.verifyMagicLink(token)
    },
    async verifyMagicLink(token: string) {
      const session = await this.api<{ access_token: string; user: User }>('/auth/verify', {
        method: 'POST',
        body: JSON.stringify({ token }),
      })
      this.token = session.access_token
      this.user = session.user
      localStorage.setItem('mentormind_token', session.access_token)
      await this.loadDashboard()
    },
    async bootstrap() {
      if (!this.token) return
      try {
        const user = await this.api<User>('/me')
        this.user = user
        await this.loadDashboard()
      } catch {
        this.logout()
      }
    },
    logout() {
      this.token = null
      this.user = null
      this.dashboard = null
      this.selectedTopicId = ''
      localStorage.removeItem('mentormind_token')
    },
    async loadDashboard() {
      this.dashboard = await this.api<Dashboard>('/dashboard')
      if (!this.selectedTopicId && this.dashboard.topics[0]) {
        this.selectedTopicId = this.dashboard.topics[0].id
        await this.loadTopicWorkspace()
      }
    },
    async createTopic(title: string, goal: string, targetDeadlineDays: number | null) {
      const topic = await this.api<Topic>('/topics', {
        method: 'POST',
        body: JSON.stringify({ title, goal, target_deadline_days: targetDeadlineDays }),
      })
      await this.loadDashboard()
      this.selectedTopicId = topic.id
      await this.loadTopicWorkspace()
    },
    async selectTopic(topicId: string) {
      this.selectedTopicId = topicId
      await this.loadTopicWorkspace()
    },
    async loadTopicWorkspace() {
      if (!this.selectedTopicId) return
      this.resources = await this.api<Resource[]>(`/topics/${this.selectedTopicId}/resources`)
    },
    async generateLesson(concept?: string) {
      this.lesson = await this.api<Lesson>(`/topics/${this.selectedTopicId}/lessons/generate`, {
        method: 'POST',
        body: JSON.stringify({ concept: concept || null, visual_mode: true }),
      })
    },
    async generateQuiz() {
      const quiz = await this.api<{ questions: QuizQuestion[] }>(`/topics/${this.selectedTopicId}/quizzes/generate`)
      this.quiz = quiz.questions
    },
    async generateFlashcards() {
      this.flashcards = await this.api<Flashcard[]>(`/topics/${this.selectedTopicId}/flashcards/generate`, {
        method: 'POST',
        body: JSON.stringify({ count: 5 }),
      })
    },
    async createStudyPlan(days: number) {
      this.studyPlan = await this.api<StudyPlan>(`/topics/${this.selectedTopicId}/study-plans`, {
        method: 'POST',
        body: JSON.stringify({ duration_days: days }),
      })
    },
    async askTutor(message: string) {
      const response = await this.api<{ answer: string; diagram_mermaid: string | null }>('/tutor/chat', {
        method: 'POST',
        body: JSON.stringify({ topic_id: this.selectedTopicId, message, visual_mode: true }),
      })
      this.tutorAnswer = response.answer
      this.tutorDiagram = response.diagram_mermaid
    },
    async ingestNote(text: string) {
      await this.api('/rag/documents', {
        method: 'POST',
        body: JSON.stringify({ filename: 'learning-note.txt', content_type: 'text/plain', text }),
      })
      const results = await this.api<{ content: string }[]>('/rag/search', {
        method: 'POST',
        body: JSON.stringify({ query: text.split(/\s+/).slice(0, 4).join(' ') }),
      })
      this.ragResults = results
    },
    async uploadDocument(file: File) {
      this.uploadStatus = `Uploading ${file.name}...`
      const form = new FormData()
      form.append('file', file)
      await this.api('/rag/upload', {
        method: 'POST',
        body: form,
      })
      const results = await this.api<{ content: string }[]>('/rag/search', {
        method: 'POST',
        body: JSON.stringify({ query: file.name.split(/[.\-_ ]/).slice(0, 3).join(' ') || 'learning' }),
      })
      this.ragResults = results
      this.uploadStatus = `${file.name} processed`
    },
    async pollJob(jobId: string) {
      for (let attempt = 0; attempt < 15; attempt += 1) {
        const job = await this.api<{ status: string; error: string | null }>(`/jobs/${jobId}`)
        if (job.status === 'completed') return
        if (job.status === 'failed') throw new Error(job.error || 'Upload job failed')
        await new Promise((resolve) => window.setTimeout(resolve, 500))
      }
      throw new Error('Upload job did not finish in time')
    },
    async summarizeMemory() {
      this.memorySummary = await this.api('/memory/summary')
    },
    async markResource(resourceId: string, status: string) {
      const updated = await this.api<Resource>(`/resources/${resourceId}`, {
        method: 'PATCH',
        body: JSON.stringify({ status }),
      })
      this.resources = this.resources.map((resource) => (resource.id === updated.id ? updated : resource))
    },
    async completeNextNode() {
      const topic = this.dashboard?.topics.find((item) => item.id === this.selectedTopicId)
      const node = topic?.nodes.find((item) => item.status !== 'completed')
      if (!topic || !node) return
      await this.api(`/topics/${topic.id}/nodes/${node.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ status: 'completed', mastery_level: 0.85 }),
      })
      await this.loadDashboard()
      this.selectedTopicId = topic.id
      await this.loadTopicWorkspace()
    },
    async api<T>(path: string, options: RequestInit = {}): Promise<T> {
      this.loading = true
      this.error = ''
      try {
        const headers = new Headers(options.headers)
        if (!(options.body instanceof FormData)) {
          headers.set('Content-Type', 'application/json')
        }
        if (this.token) headers.set('Authorization', `Bearer ${this.token}`)
        const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
        if (!response.ok) {
          const detail = await response.json().catch(() => ({ detail: response.statusText }))
          throw new Error(typeof detail.detail === 'string' ? detail.detail : response.statusText)
        }
        return (await response.json()) as T
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'Request failed'
        throw error
      } finally {
        this.loading = false
      }
    },
  },
})
