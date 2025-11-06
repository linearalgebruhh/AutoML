<template>
  <div class="h-full">
    <!-- 训练历史控制 -->
    <div class="mb-4 flex items-center justify-between">
      <h3 class="text-lg font-semibold text-gray-900">训练历史</h3>
      <div class="flex items-center space-x-4">
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">训练轮数:</label>
          <span class="px-2 py-1 bg-blue-100 text-blue-800 text-sm rounded">
            {{ trainingData.epochs }} epochs
          </span>
        </div>
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">图表类型:</label>
          <select 
            v-model="selectedChartType" 
            class="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="loss">损失曲线</option>
            <option value="accuracy">准确率曲线</option>
            <option value="metrics">F1/Precision/Recall曲线</option>
          </select>
        </div>
      </div>
    </div>

    <!-- 图表容器 -->
    <div class="h-96 bg-white border rounded-lg p-4">
      <!-- 损失曲线 -->
      <div v-if="selectedChartType === 'loss' && hasLossData" class="h-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-md font-medium text-gray-800">训练/验证损失曲线</h4>
        </div>
        <div class="h-80">
          <LossCurve :data="lossData" />
        </div>
      </div>

      <!-- 准确率曲线 -->
      <div v-else-if="selectedChartType === 'accuracy' && hasAccuracyData" class="h-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-md font-medium text-gray-800">训练/验证准确率曲线</h4>
        </div>
        <div class="h-80">
          <AccuracyCurve :data="accuracyData" />
        </div>
      </div>

      <!-- 指标曲线 -->
      <div v-else-if="selectedChartType === 'metrics' && hasMetricsData" class="h-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-md font-medium text-gray-800">F1-Score、Precision、Recall 曲线</h4>
        </div>
        <div class="h-80">
          <MetricsCurve :data="metricsData" />
        </div>
      </div>

      <!-- 无数据状态 -->
      <div v-else class="flex items-center justify-center h-full text-gray-500">
        <div class="text-center">
          <div class="text-4xl mb-2">📈</div>
          <p>暂无训练历史数据</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import LossCurve from './LossCurve.vue'
import AccuracyCurve from './AccuracyCurve.vue'
import MetricsCurve from './MetricsCurve.vue'

// Props
const props = defineProps({
  data: {
    type: Object,
    required: true
  }
})

// 响应式数据
const selectedChartType = ref('loss')

// 计算属性
const trainingData = computed(() => props.data || {})

const hasLossData = computed(() => {
  return trainingData.value.train_loss && trainingData.value.train_loss.length > 0
})

const hasAccuracyData = computed(() => {
  return trainingData.value.train_accuracy && trainingData.value.train_accuracy.length > 0
})

const hasMetricsData = computed(() => {
  return trainingData.value.train_f1 && trainingData.value.train_f1.length > 0
})

const lossData = computed(() => {
  if (!hasLossData.value) return null
  
  return {
    epochs: Array.from({ length: trainingData.value.epochs }, (_, i) => i + 1),
    train_loss: trainingData.value.train_loss,
    val_loss: trainingData.value.val_loss || []
  }
})

const accuracyData = computed(() => {
  if (!hasAccuracyData.value) return null
  
  return {
    epochs: Array.from({ length: trainingData.value.epochs }, (_, i) => i + 1),
    train_accuracy: trainingData.value.train_accuracy,
    val_accuracy: trainingData.value.val_accuracy || []
  }
})

const metricsData = computed(() => {
  if (!hasMetricsData.value) return null
  
  return {
    epochs: Array.from({ length: trainingData.value.epochs }, (_, i) => i + 1),
    train_f1: trainingData.value.train_f1,
    train_precision: trainingData.value.train_precision,
    train_recall: trainingData.value.train_recall
  }
})
</script>
