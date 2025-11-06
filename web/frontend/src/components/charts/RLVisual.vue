<template>
  <div class="rl-visualization">
    <!-- 奖励曲线 -->
    <div v-if="visualizationData.rewards_curve" class="chart-container mb-6">
      <h3 class="text-lg font-medium text-gray-900 mb-4">奖励曲线</h3>
      <div class="bg-gray-50 rounded-lg p-4 h-64">
        <canvas ref="rewardsChart" class="w-full h-full"></canvas>
      </div>
    </div>

    <!-- 损失曲线 -->
    <div v-if="visualizationData.loss_curve" class="chart-container mb-6">
      <h3 class="text-lg font-medium text-gray-900 mb-4">损失曲线</h3>
      <div class="bg-gray-50 rounded-lg p-4 h-64">
        <canvas ref="lossChart" class="w-full h-full"></canvas>
      </div>
    </div>

    <!-- Q值分布 -->
    <div v-if="visualizationData.q_values" class="chart-container mb-6">
      <h3 class="text-lg font-medium text-gray-900 mb-4">Q值分布</h3>
      <div class="bg-gray-50 rounded-lg p-4 h-64">
        <canvas ref="qValuesChart" class="w-full h-full"></canvas>
      </div>
    </div>

    <!-- 策略可视化 -->
    <div v-if="visualizationData.q_values" class="chart-container">
      <h3 class="text-lg font-medium text-gray-900 mb-4">策略可视化</h3>
      <div class="bg-gray-50 rounded-lg p-4">
        <div class="grid grid-cols-5 gap-2">
          <div 
            v-for="(qValue, index) in visualizationData.q_values.slice(0, 25)" 
            :key="index"
            class="bg-white rounded p-2 text-center"
            :class="getQValueClass(qValue.max_q_value)"
          >
            <div class="text-xs text-gray-600">状态 {{ qValue.state }}</div>
            <div class="text-sm font-medium">{{ qValue.max_q_value.toFixed(2) }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'

const props = defineProps({
  visualizationData: {
    type: Object,
    required: true
  }
})

const rewardsChart = ref(null)
const lossChart = ref(null)
const qValuesChart = ref(null)

let rewardsChartInstance = null
let lossChartInstance = null
let qValuesChartInstance = null

const getQValueClass = (value) => {
  if (value > 0.5) return 'bg-green-100 text-green-800'
  if (value > 0) return 'bg-yellow-100 text-yellow-800'
  return 'bg-red-100 text-red-800'
}

const createChart = (canvas, data, type = 'line') => {
  if (!canvas) return null
  
  const ctx = canvas.getContext('2d')
  const width = canvas.width
  const height = canvas.height
  
  // 清除画布
  ctx.clearRect(0, 0, width, height)
  
  if (type === 'line') {
    drawLineChart(ctx, data, width, height)
  } else if (type === 'bar') {
    drawBarChart(ctx, data, width, height)
  }
}

const drawLineChart = (ctx, data, width, height) => {
  if (!data.episodes || !data.rewards) return
  
  const padding = 40
  const chartWidth = width - 2 * padding
  const chartHeight = height - 2 * padding
  
  // 绘制坐标轴
  ctx.strokeStyle = '#e5e7eb'
  ctx.lineWidth = 1
  
  // X轴
  ctx.beginPath()
  ctx.moveTo(padding, height - padding)
  ctx.lineTo(width - padding, height - padding)
  ctx.stroke()
  
  // Y轴
  ctx.beginPath()
  ctx.moveTo(padding, padding)
  ctx.lineTo(padding, height - padding)
  ctx.stroke()
  
  // 绘制数据线
  if (data.episodes.length > 1) {
    ctx.strokeStyle = '#3b82f6'
    ctx.lineWidth = 2
    ctx.beginPath()
    
    const maxEpisode = Math.max(...data.episodes)
    const minReward = Math.min(...data.rewards)
    const maxReward = Math.max(...data.rewards)
    const rewardRange = maxReward - minReward || 1
    
    data.episodes.forEach((episode, index) => {
      const x = padding + (episode / maxEpisode) * chartWidth
      const y = height - padding - ((data.rewards[index] - minReward) / rewardRange) * chartHeight
      
      if (index === 0) {
        ctx.moveTo(x, y)
      } else {
        ctx.lineTo(x, y)
      }
    })
    
    ctx.stroke()
  }
  
  // 绘制数据点
  ctx.fillStyle = '#3b82f6'
  data.episodes.forEach((episode, index) => {
    const x = padding + (episode / Math.max(...data.episodes)) * chartWidth
    const y = height - padding - ((data.rewards[index] - Math.min(...data.rewards)) / (Math.max(...data.rewards) - Math.min(...data.rewards) || 1)) * chartHeight
    
    ctx.beginPath()
    ctx.arc(x, y, 3, 0, 2 * Math.PI)
    ctx.fill()
  })
}

const drawBarChart = (ctx, data, width, height) => {
  if (!data || data.length === 0) return
  
  const padding = 40
  const chartWidth = width - 2 * padding
  const chartHeight = height - 2 * padding
  const barWidth = chartWidth / data.length
  
  const maxValue = Math.max(...data.map(d => d.max_q_value))
  
  data.forEach((item, index) => {
    const barHeight = (item.max_q_value / maxValue) * chartHeight
    const x = padding + index * barWidth
    const y = height - padding - barHeight
    
    ctx.fillStyle = item.max_q_value > 0 ? '#10b981' : '#ef4444'
    ctx.fillRect(x, y, barWidth - 2, barHeight)
  })
}

const updateCharts = () => {
  nextTick(() => {
    if (props.visualizationData.rewards_curve && rewardsChart.value) {
      createChart(rewardsChart.value, props.visualizationData.rewards_curve, 'line')
    }
    
    if (props.visualizationData.loss_curve && lossChart.value) {
      createChart(lossChart.value, props.visualizationData.loss_curve, 'line')
    }
    
    if (props.visualizationData.q_values && qValuesChart.value) {
      createChart(qValuesChart.value, props.visualizationData.q_values, 'bar')
    }
  })
}

watch(() => props.visualizationData, updateCharts, { deep: true })

onMounted(() => {
  updateCharts()
})
</script>

<style scoped>
.chart-container {
  @apply bg-white rounded-lg shadow p-6;
}

canvas {
  max-width: 100%;
  height: auto;
}
</style>
