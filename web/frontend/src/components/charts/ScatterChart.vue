<template>
  <div ref="chartRef" class="w-full h-full"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

// Props
const props = defineProps({
  data: {
    type: Object,
    required: true
  }
})

// 响应式数据
const chartRef = ref(null)
let chartInstance = null

// 监听数据变化
watch(() => props.data, () => {
  if (chartInstance) {
    updateChart()
  }
}, { deep: true })

// 生命周期
onMounted(() => {
  initChart()
})

// 方法
const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    updateChart()
    
    // 响应式处理
    window.addEventListener('resize', () => {
      chartInstance?.resize()
    })
  }
}

const updateChart = () => {
  if (!chartInstance || !props.data) return
  
  const points = props.data.points || []
  
  // 按类型分组数据
  const trainData = points.filter(p => p.type === 'train')
  const testData = points.filter(p => p.type === 'test')
  const predictionData = points.filter(p => p.type === 'prediction')
  
  // 构建ECharts配置
  const option = {
    title: {
      text: '数据分布与预测结果',
      left: 'center'
    },
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        const data = params.data
        let tooltip = `X: ${data[0].toFixed(3)}<br/>Y: ${data[1].toFixed(3)}`
        
        if (data[2] !== undefined) tooltip += `<br/>真实标签: ${data[2]}`
        if (data[3] !== undefined) tooltip += `<br/>预测标签: ${data[3]}`
        if (data[4] !== undefined) tooltip += `<br/>类型: ${data[4]}`
        if (data[5] !== undefined) tooltip += `<br/>聚类: ${data[5]}`
        
        return tooltip
      }
    },
    legend: {
      data: ['训练数据', '测试数据', '预测数据', '聚类结果'],
      top: 30
    },
    xAxis: {
      type: 'value',
      name: '特征 1'
    },
    yAxis: {
      type: 'value',
      name: '特征 2'
    },
    series: []
  }
  
  // 添加训练数据
  if (trainData.length > 0) {
    option.series.push({
      name: '训练数据',
      type: 'scatter',
      data: trainData.map(p => [p.x, p.y, p.label, p.pred, 'train']),
      symbolSize: 6,
      itemStyle: {
        color: '#3b82f6'
      }
    })
  }
  
  // 添加测试数据
  if (testData.length > 0) {
    option.series.push({
      name: '测试数据',
      type: 'scatter',
      data: testData.map(p => [p.x, p.y, p.label, p.pred, 'test']),
      symbolSize: 8,
      itemStyle: {
        color: '#ef4444'
      }
    })
  }
  
  // 添加预测数据（回归）
  if (predictionData.length > 0) {
    option.series.push({
      name: '预测数据',
      type: 'scatter',
      data: predictionData.map(p => [p.x, p.y, 'prediction']),
      symbolSize: 6,
      itemStyle: {
        color: '#10b981'
      }
    })
  }
  
  // 添加聚类数据
  const clusteringData = points.filter(p => p.cluster !== undefined)
  if (clusteringData.length > 0) {
    const clusters = [...new Set(clusteringData.map(p => p.cluster))]
    clusters.forEach(clusterId => {
      const clusterPoints = clusteringData.filter(p => p.cluster === clusterId)
      option.series.push({
        name: `聚类 ${clusterId}`,
        type: 'scatter',
        data: clusterPoints.map(p => [p.x, p.y, p.cluster, undefined, undefined, clusterId]),
        symbolSize: 6,
        itemStyle: {
          color: getClusterColor(clusterId)
        }
      })
    })
  }
  
  chartInstance.setOption(option)
}

const getClusterColor = (clusterId) => {
  const colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4', '#84cc16', '#f97316']
  return colors[clusterId % colors.length]
}
</script>
