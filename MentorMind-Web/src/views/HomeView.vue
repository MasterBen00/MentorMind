<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useLearningStore } from '@/stores/learning'
import MermaidDiagram from '@/components/MermaidDiagram.vue'

const store = useLearningStore()
const {
  error,
  flashcards,
  isAuthenticated,
  knowledgeNodes,
  lesson,
  loading,
  memorySummary,
  metrics,
  quiz,
  ragResults,
  resources,
  selectedTopic,
  studyPlan,
  topics,
  tutorAnswer,
  tutorDiagram,
  uploadStatus,
  user,
} = storeToRefs(store)

const email = ref('learner@example.com')
const topicTitle = ref('Kafka')
const topicGoal = ref('Learn Kafka in 2 weeks')
const targetDays = ref(14)
const tutorQuestion = ref('Explain Kafka partitions with a diagram')
const noteText = ref('Kafka partitions distribute topic data across brokers and affect consumer parallelism.')
const studyPlanDays = ref(14)
const fileInput = ref<HTMLInputElement | null>(null)
const activeSection = ref('#dashboard')

const milestones = computed(() => {
  if (!studyPlan.value) return []
  try {
    return JSON.parse(studyPlan.value.milestones_json) as { day: number; focus: string; deliverable: string }[]
  } catch {
    return []
  }
})

function syncActiveSection() {
  activeSection.value = window.location.hash || '#dashboard'
}

onMounted(() => {
  syncActiveSection()
  window.addEventListener('hashchange', syncActiveSection)
  void store.bootstrap()
})

onUnmounted(() => {
  window.removeEventListener('hashchange', syncActiveSection)
})
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar" aria-label="Primary">
      <div class="brand">MentorMind</div>
      <nav>
        <a class="nav-item" :class="{ active: activeSection === '#dashboard' }" href="#dashboard">Dashboard</a>
        <a class="nav-item" :class="{ active: activeSection === '#workspace' }" href="#workspace">Workspace</a>
        <a class="nav-item" :class="{ active: activeSection === '#tutor' }" href="#tutor">Tutor</a>
        <a class="nav-item" :class="{ active: activeSection === '#resources' }" href="#resources">Resources</a>
        <a class="nav-item" :class="{ active: activeSection === '#rag' }" href="#rag">RAG</a>
      </nav>
      <button v-if="isAuthenticated" class="button secondary sidebar-action" type="button" @click="store.logout()">
        Sign out
      </button>
    </aside>

    <main class="main-panel">
      <section id="dashboard" class="topbar">
        <div>
          <p class="eyebrow">AI learning coach</p>
          <h1>MentorMind</h1>
          <p class="muted">A memory-aware tutor for lessons, quizzes, flashcards, resources, notes, and study plans.</p>
        </div>
        <form v-if="!isAuthenticated" class="auth-strip" @submit.prevent="store.requestMagicLink(email)">
          <input v-model="email" aria-label="Email" type="email" />
          <button class="button" type="submit" :disabled="loading">Send magic link</button>
        </form>
        <div v-else class="session-pill">{{ user?.email }}</div>
      </section>

      <p v-if="error" class="error-banner">{{ error }}</p>

      <section class="metrics" aria-label="Learning metrics">
        <article class="card">
          <p class="muted">Active topics</p>
          <div class="metric-value">{{ metrics.activeTopics }}</div>
        </article>
        <article class="card">
          <p class="muted">Avg completion</p>
          <div class="metric-value">{{ metrics.averageCompletion }}%</div>
        </article>
        <article class="card">
          <p class="muted">Study streak</p>
          <div class="metric-value">{{ metrics.currentStreak }}d</div>
        </article>
        <article class="card">
          <p class="muted">Weak areas</p>
          <div class="metric-value">{{ metrics.weakAreas }}</div>
        </article>
      </section>

      <section v-if="isAuthenticated" class="card create-topic">
        <div>
          <h2>Create Learning Topic</h2>
          <p class="muted">MentorMind creates a roadmap, then adapts lessons and practice around your progress.</p>
        </div>
        <form class="topic-form" @submit.prevent="store.createTopic(topicTitle, topicGoal, targetDays)">
          <input v-model="topicTitle" aria-label="Topic title" placeholder="Kafka, IELTS, Kubernetes..." />
          <input v-model="topicGoal" aria-label="Topic goal" placeholder="Goal" />
          <input v-model.number="targetDays" aria-label="Target days" min="1" max="365" type="number" />
          <button class="button" type="submit" :disabled="loading">Create</button>
        </form>
      </section>

      <div class="dashboard-grid">
        <section class="card">
          <div class="section-title">
            <div>
              <h2>Learning Topics</h2>
              <p class="muted">Select a topic to generate lessons, quizzes, flashcards, and plans.</p>
            </div>
          </div>
          <div v-if="topics.length" class="topic-list">
            <button
              v-for="topic in topics"
              :key="topic.id"
              class="topic-card topic-button"
              :class="{ selected: topic.id === selectedTopic?.id }"
              type="button"
              @click="store.selectTopic(topic.id)"
            >
              <div class="topic-header">
                <div>
                  <p class="topic-title">{{ topic.title }}</p>
                  <p class="muted">{{ topic.goal || 'Adaptive learning roadmap' }}</p>
                </div>
                <span class="tag">{{ topic.completion_percentage }}%</span>
              </div>
              <div class="progress-track" aria-hidden="true">
                <div class="progress-fill" :style="{ width: `${topic.completion_percentage}%` }"></div>
              </div>
              <div class="tag-row">
                <span v-for="node in topic.nodes.slice(0, 5)" :key="node.id" class="tag">{{ node.title }}</span>
              </div>
            </button>
          </div>
          <p v-else class="muted empty-state">
            Sign in and create your first topic. Kafka is prefilled because it exercises the full learning workflow nicely.
          </p>
        </section>

        <aside class="card">
          <div class="section-title">
            <div>
              <h2>Knowledge Map</h2>
              <p class="muted">Known, current, and upcoming concepts.</p>
            </div>
            <button class="button secondary" type="button" :disabled="!selectedTopic || loading" @click="store.completeNextNode()">
              Complete next
            </button>
          </div>
          <div class="knowledge-map">
            <div v-for="node in knowledgeNodes" :key="node.label" class="map-node" :class="node.state">
              <span>{{ node.label }}</span>
              <span class="tag">{{ node.status }}</span>
            </div>
          </div>
        </aside>
      </div>

      <section id="workspace" class="workspace-grid">
        <article class="card">
          <div class="section-title">
            <div>
              <h2>Lesson Studio</h2>
              <p class="muted">Generate an adaptive lesson and Mermaid diagram.</p>
            </div>
            <button class="button" type="button" :disabled="!selectedTopic || loading" @click="store.generateLesson()">
              Generate
            </button>
          </div>
          <div v-if="lesson" class="output-panel">
            <h3>{{ lesson.title }}</h3>
            <pre>{{ lesson.content_markdown }}</pre>
            <MermaidDiagram v-if="lesson.diagram_mermaid" :code="lesson.diagram_mermaid" />
          </div>
        </article>

        <article class="card">
          <div class="section-title">
            <div>
              <h2>Quiz Engine</h2>
              <p class="muted">Generate mixed assessments from the topic roadmap.</p>
            </div>
            <button class="button" type="button" :disabled="!selectedTopic || loading" @click="store.generateQuiz()">
              Generate
            </button>
          </div>
          <div class="stack-list">
            <div v-for="question in quiz" :key="question.id" class="resource-item">
              <strong>{{ question.prompt }}</strong>
              <p class="muted">{{ question.answer }}</p>
            </div>
          </div>
        </article>

        <article class="card">
          <div class="section-title">
            <div>
              <h2>Flashcards</h2>
              <p class="muted">Create review cards with success-rate tracking.</p>
            </div>
            <button class="button" type="button" :disabled="!selectedTopic || loading" @click="store.generateFlashcards()">
              Generate
            </button>
          </div>
          <div class="stack-list">
            <div v-for="card in flashcards" :key="card.id" class="resource-item">
              <strong>{{ card.question }}</strong>
              <p class="muted">{{ card.answer }}</p>
              <span class="tag">{{ Math.round(card.success_rate * 100) }}% recall</span>
            </div>
          </div>
        </article>

        <article class="card">
          <div class="section-title">
            <div>
              <h2>Study Plan</h2>
              <p class="muted">Generate milestones from your roadmap.</p>
            </div>
            <div class="inline-controls">
              <input v-model.number="studyPlanDays" aria-label="Study plan days" type="number" min="1" max="365" />
              <button class="button" type="button" :disabled="!selectedTopic || loading" @click="store.createStudyPlan(studyPlanDays)">
                Plan
              </button>
            </div>
          </div>
          <div class="stack-list">
            <div v-for="milestone in milestones" :key="`${milestone.day}-${milestone.focus}`" class="resource-item">
              <strong>Day {{ milestone.day }}: {{ milestone.focus }}</strong>
              <p class="muted">{{ milestone.deliverable }}</p>
            </div>
          </div>
        </article>
      </section>

      <section id="tutor" class="card resources-card">
        <div class="section-title">
          <div>
            <h2>AI Tutor</h2>
            <p class="muted">Ask a memory-aware question. Visual mode returns Mermaid.</p>
          </div>
        </div>
        <form class="wide-form" @submit.prevent="store.askTutor(tutorQuestion)">
          <input v-model="tutorQuestion" aria-label="Tutor question" />
          <button class="button" type="submit" :disabled="!selectedTopic || loading">Ask</button>
        </form>
        <div v-if="tutorAnswer" class="output-panel">
          <pre>{{ tutorAnswer }}</pre>
          <MermaidDiagram v-if="tutorDiagram" :code="tutorDiagram" />
        </div>
      </section>

      <section id="resources" class="card resources-card">
        <div class="section-title">
          <div>
            <h2>Recommended Resources</h2>
            <p class="muted">Ranked and tracked so the same links do not keep coming back blindly.</p>
          </div>
        </div>
        <div class="resource-list">
          <article v-for="resource in resources" :key="resource.id" class="resource-item">
            <strong>{{ resource.quality_rank }}. {{ resource.title }}</strong>
            <p class="muted">{{ resource.reason }}</p>
            <div class="tag-row">
              <a class="tag" :href="resource.url" target="_blank" rel="noreferrer">{{ resource.provider }}</a>
              <span class="tag">{{ resource.resource_type }}</span>
              <button class="tag tag-button" type="button" @click="store.markResource(resource.id, 'bookmarked')">
                {{ resource.status }}
              </button>
            </div>
          </article>
        </div>
      </section>

      <section id="rag" class="card resources-card">
        <div class="section-title">
          <div>
            <h2>Learning Notes RAG</h2>
            <p class="muted">Paste notes to chunk, store, and retrieve against your learning memory.</p>
          </div>
        </div>
        <form class="notes-form" @submit.prevent="store.ingestNote(noteText)">
          <textarea v-model="noteText" aria-label="Learning note"></textarea>
          <div class="inline-controls wrap">
            <button class="button" type="submit" :disabled="!isAuthenticated || loading">Save note</button>
            <input ref="fileInput" class="file-input" type="file" accept=".pdf,.docx,.txt,.md,.markdown" />
            <button
              class="button secondary"
              type="button"
              :disabled="!isAuthenticated || loading"
              @click="fileInput?.files?.[0] && store.uploadDocument(fileInput.files[0])"
            >
              Upload
            </button>
            <button class="button secondary" type="button" :disabled="!isAuthenticated || loading" @click="store.summarizeMemory()">
              Summarize memory
            </button>
          </div>
        </form>
        <div class="stack-list">
          <div v-if="uploadStatus" class="resource-item">
            <strong>Upload status</strong>
            <p class="muted">{{ uploadStatus }}</p>
          </div>
          <div v-for="result in ragResults" :key="result.content" class="resource-item">
            <p>{{ result.content }}</p>
          </div>
        </div>
        <div v-if="memorySummary" class="memory-grid">
          <div class="resource-item">
            <strong>Strengths</strong>
            <p class="muted">{{ memorySummary.strengths.join(', ') || 'No strengths recorded yet.' }}</p>
          </div>
          <div class="resource-item">
            <strong>Weak Areas</strong>
            <p class="muted">{{ memorySummary.weak_areas.join(', ') || 'No weak areas recorded yet.' }}</p>
          </div>
          <div class="resource-item">
            <strong>Next Recommendations</strong>
            <p class="muted">{{ memorySummary.next_recommendations.join(', ') }}</p>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>
