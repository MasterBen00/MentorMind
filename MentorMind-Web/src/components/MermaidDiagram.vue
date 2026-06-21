<script setup lang="ts">
import mermaid from 'mermaid'
import { computed, onMounted, ref, watch } from 'vue'

const props = defineProps<{
  code: string
}>()

const rendered = ref('')
const error = ref('')
const diagramId = computed(() => `mermaid-${Math.abs(hashCode(props.code))}`)

mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', theme: 'base' })

function hashCode(value: string) {
  let hash = 0
  for (let index = 0; index < value.length; index += 1) {
    hash = (hash << 5) - hash + value.charCodeAt(index)
    hash |= 0
  }
  return hash
}

async function renderDiagram() {
  try {
    error.value = ''
    const result = await mermaid.render(diagramId.value, props.code)
    rendered.value = result.svg
  } catch {
    rendered.value = ''
    error.value = props.code
  }
}

onMounted(renderDiagram)
watch(() => props.code, renderDiagram)
</script>

<template>
  <div class="mermaid-frame">
    <div v-if="rendered" class="mermaid-output" v-html="rendered"></div>
    <code v-else>{{ error || code }}</code>
  </div>
</template>

