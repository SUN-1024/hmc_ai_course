<template>
  <div class="code-viewer">
    <div class="code-viewer-header">
      <div class="file-info">
        <span class="file-name">{{ fileName }}</span>
        <span class="file-size" v-if="fileSize">{{ formatFileSize(fileSize) }}</span>
      </div>
      <div class="code-actions">
        <el-button size="small" @click="copyCode" :disabled="!code">
          <el-icon><CopyDocument /></el-icon>
          复制代码
        </el-button>
        <el-button size="small" @click="downloadCode" :disabled="!code">
          <el-icon><Download /></el-icon>
          下载
        </el-button>
        <el-button size="small" @click="toggleWrap" :type="wordWrap ? 'primary' : 'default'">
          <el-icon><Switch /></el-icon>
          {{ wordWrap ? '关闭换行' : '开启换行' }}
        </el-button>
      </div>
    </div>

    <div class="code-container">
      <div class="line-numbers">
        <span
          v-for="lineNumber in lineCount"
          :key="lineNumber"
          class="line-number"
        >
          {{ lineNumber }}
        </span>
      </div>
      <pre
        class="code-content"
        :class="{ 'word-wrap': wordWrap }"
        ref="codeElement"
      >
        <code
          v-if="code"
          :class="languageClass"
        >{{ code }}</code>
        <div v-else class="no-code">
          <el-empty description="暂无代码内容" />
        </div>
      </pre>
    </div>

    <!-- Language Selection -->
    <div class="language-selector" v-if="showLanguageSelector">
      <el-select v-model="selectedLanguage" size="small" placeholder="选择语言">
        <el-option
          v-for="lang in supportedLanguages"
          :key="lang.value"
          :label="lang.label"
          :value="lang.value"
        />
      </el-select>
    </div>

    <!-- Copy Success Message -->
    <el-message
      v-if="showCopySuccess"
      type="success"
      :duration="2000"
      @close="showCopySuccess = false"
      class="copy-message"
    >
      代码已复制到剪贴板
    </el-message>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { CopyDocument, Download, Switch } from '@element-plus/icons-vue'

interface Props {
  code?: string
  fileName?: string
  fileSize?: number
  language?: string
  showLanguageSelector?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  code: '',
  fileName: 'code.txt',
  fileSize: 0,
  language: 'text',
  showLanguageSelector: false
})

const wordWrap = ref(false)
const selectedLanguage = ref(props.language)
const showCopySuccess = ref(false)
const codeElement = ref<HTMLElement>()

// Supported programming languages
const supportedLanguages = [
  { value: 'python', label: 'Python' },
  { value: 'javascript', label: 'JavaScript' },
  { value: 'typescript', label: 'TypeScript' },
  { value: 'java', label: 'Java' },
  { value: 'cpp', label: 'C++' },
  { value: 'c', label: 'C' },
  { value: 'html', label: 'HTML' },
  { value: 'css', label: 'CSS' },
  { value: 'sql', label: 'SQL' },
  { value: 'json', label: 'JSON' },
  { value: 'xml', label: 'XML' },
  { value: 'markdown', label: 'Markdown' },
  { value: 'bash', label: 'Bash' },
  { value: 'text', label: 'Text' }
]

// Computed properties
const lineCount = computed(() => {
  if (!props.code) return 0
  return props.code.split('\n').length
})

const languageClass = computed(() => {
  return `language-${selectedLanguage.value}`
})

// Methods
const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const copyCode = async () => {
  if (!props.code) return

  try {
    await navigator.clipboard.writeText(props.code)
    showCopySuccess.value = true
    setTimeout(() => {
      showCopySuccess.value = false
    }, 2000)
  } catch (err) {
    ElMessage.error('复制失败，请手动复制代码')
  }
}

const downloadCode = () => {
  if (!props.code) return

  const blob = new Blob([props.code], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = props.fileName
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

const toggleWrap = () => {
  wordWrap.value = !wordWrap.value
}

// Watch for language changes
watch(() => props.language, (newLang) => {
  selectedLanguage.value = newLang
})

// Watch for selected language changes
watch(selectedLanguage, (newLang) => {
  // Emit language change event if needed
  // This allows parent components to react to language changes
})

onMounted(() => {
  // Apply syntax highlighting if a highlighting library is available
  applySyntaxHighlighting()
})

const applySyntaxHighlighting = () => {
  // This is a placeholder for actual syntax highlighting
  // In a real implementation, you would integrate with a library like Prism.js or Highlight.js
  // For now, we'll just add basic CSS classes
  if (codeElement.value) {
    // Basic syntax highlighting can be done via CSS
    // More advanced highlighting would require a dedicated library
  }
}
</script>

<style scoped>
.code-viewer {
  border: 1px solid #e1e8ed;
  border-radius: 8px;
  background: white;
  overflow: hidden;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 14px;
  line-height: 1.5;
}

.code-viewer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f8f9fa;
  border-bottom: 1px solid #e1e8ed;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.file-name {
  font-weight: 600;
  color: #2c3e50;
}

.file-size {
  font-size: 12px;
  color: #7f8c8d;
  background: #e9ecef;
  padding: 2px 8px;
  border-radius: 4px;
}

.code-actions {
  display: flex;
  gap: 8px;
}

.code-container {
  display: flex;
  position: relative;
  max-height: 500px;
  overflow: auto;
}

.line-numbers {
  background: #f8f9fa;
  padding: 16px 8px 16px 16px;
  border-right: 1px solid #e1e8ed;
  text-align: right;
  user-select: none;
  min-width: 60px;
  color: #7f8c8d;
  font-size: 12px;
}

.line-number {
  display: block;
  line-height: 1.5;
}

.code-content {
  flex: 1;
  margin: 0;
  padding: 16px;
  overflow-x: auto;
  background: white;
}

.code-content.word-wrap {
  white-space: pre-wrap;
  word-wrap: break-word;
}

.code-content:not(.word-wrap) {
  white-space: pre;
}

.code-content code {
  display: block;
  color: #2c3e50;
}

.no-code {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
}

.language-selector {
  padding: 12px 16px;
  border-top: 1px solid #e1e8ed;
  background: #f8f9fa;
}

.copy-message {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 2000;
}

/* Basic syntax highlighting colors */
.language-python .keyword { color: #d73a49; }
.language-python .string { color: #032f62; }
.language-python .comment { color: #6a737d; }

.language-javascript .keyword { color: #d73a49; }
.language-javascript .string { color: #032f62; }
.language-javascript .number { color: #005cc5; }

.language-typescript .keyword { color: #d73a49; }
.language-typescript .type { color: #6f42c1; }

.language-html .tag { color: #22863a; }
.language-html .attribute { color: #6f42c1; }

.language-css .property { color: #6f42c1; }
.language-css .value { color: #032f62; }

/* Responsive design */
@media (max-width: 768px) {
  .code-viewer-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .code-actions {
    width: 100%;
    justify-content: flex-end;
  }

  .line-numbers {
    min-width: 40px;
    font-size: 10px;
  }

  .code-content {
    font-size: 12px;
  }
}
</style>