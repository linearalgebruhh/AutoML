<template>
  <div ref="chartRef" class="w-full h-full"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: {
    type: Object,
    default: () => ({})
  }
})

const chartRef = ref(null)
let chartInstance = null

watch(() => props.data, () => {
  if (chartInstance) {
    updateChart()
  }
}, { deep: true })

onMounted(() => {
  initChart()
})

const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    updateChart()
    
    window.addEventListener('resize', () => {
      chartInstance?.resize()
    })
  }
}

const getClusterColor = (clusterId) => {
  const colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4', '#84cc16', '#f97316']
  return colors[clusterId % colors.length]
}

const updateChart = () => {
  if (!chartInstance || !props.data) {
    console.warn('[ClusteringVisual] 无数据')
    return
  }
  
  console.log('[ClusteringVisual] 数据:', props.data)
  
  const points = props.data.points || []
  const centroids = props.data.centroids || []
  
  if (points.length === 0) {
    console.warn('[ClusteringVisual] 数据点为空')
    return
  }
  
  // 按聚类分组
  const clusters = [...new Set(points.map(p => p.cluster).filter(c => c !== undefined))]
  
  const series = []
  
  // 添加每个聚类的数据点
  clusters.forEach(clusterId => {
    const clusterPoints = points.filter(p => p.cluster === clusterId)
    series.push({
      name: `聚类 ${clusterId}`,
      type: 'scatter',
      data: clusterPoints.map(p => [p.x, p.y]),
      symbolSize: 8,
      itemStyle: {
        color: getClusterColor(clusterId)
      }
    })
  })
  
  // 添加聚类中心
  if (centroids.length > 0) {
    series.push({
      name: '聚类中心',
      type: 'scatter',
      data: centroids.map(c => [c.x, c.y]),
      symbolSize: 20,
      symbol: 'diamond',
      itemStyle: {
        color: '#000000',
        borderColor: '#ffffff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: (params) => {
          const idx = params.dataIndex
          return `C${idx}`
        },
        position: 'top'
      }
    })
  }
  
  const option = {
    title: {
      text: '聚类结果可视化',
      left: 'center'
    },
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        if (params.seriesName === '聚类中心') {
          const idx = params.dataIndex
          return `聚类中心 ${idx}<br/>X: ${params.data[0].toFixed(3)}<br/>Y: ${params.data[1].toFixed(3)}`
        }
        return `${params.seriesName}<br/>X: ${params.data[0].toFixed(3)}<br/>Y: ${params.data[1].toFixed(3)}`
      }
    },
    legend: {
      data: [...clusters.map(c => `聚类 ${c}`), '聚类中心'],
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
    series: series
  }
  
  chartInstance.setOption(option)
}
</script>