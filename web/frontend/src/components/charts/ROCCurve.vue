<template>
  <div ref="chartRef" class="w-full h-full" style="min-height: 300px;"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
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
watch(() => props.data, (newData) => {
  console.log('[ROCCurve] 数据变化，准备更新图表:', newData)
  if (chartInstance) {
    // 使用 nextTick 确保数据完全更新后再更新图表
    nextTick(() => {
      updateChart()
    })
  } else {
    console.warn('[ROCCurve] 图表实例不存在，尝试重新初始化')
    initChart()
  }
}, { deep: true, immediate: false })

// 生命周期
onMounted(() => {
  console.log('[ROCCurve] 组件已挂载，准备初始化图表')
  // 延迟初始化，确保 DOM 完全渲染
  nextTick(() => {
    setTimeout(() => {
      initChart()
    }, 100)
  })
})

// 方法
const initChart = () => {
  if (chartRef.value) {
    try {
      chartInstance = echarts.init(chartRef.value)
      console.log('[ROCCurve] 图表初始化成功，容器尺寸:', {
        width: chartRef.value.offsetWidth,
        height: chartRef.value.offsetHeight
      })
      
      // 使用 nextTick 确保 DOM 完全渲染后再更新图表
      nextTick(() => {
        setTimeout(() => {
          updateChart()
          // 强制调整大小
          chartInstance?.resize()
        }, 200)
      })
      
      // 响应式处理
      window.addEventListener('resize', () => {
        chartInstance?.resize()
      })
    } catch (error) {
      console.error('[ROCCurve] 图表初始化失败:', error)
    }
  } else {
    console.warn('[ROCCurve] chartRef.value 不存在')
  }
}

const updateChart = () => {
  if (!chartInstance || !props.data) {
    console.warn('[ROCCurve] 无数据')
    return
  }
  
  console.log('[ROCCurve] 数据:', props.data)
  
  // 后端可能返回 fpr/tpr 数组，需要转换为 [x, y] 格式
  let rocPoints = []
  
  if (props.data.roc_points && Array.isArray(props.data.roc_points)) {
    // 如果已经是 [x, y] 格式
    rocPoints = props.data.roc_points
  } else if (props.data.fpr && props.data.tpr && Array.isArray(props.data.fpr) && Array.isArray(props.data.tpr)) {
    // 如果是 fpr/tpr 数组格式，需要组合
    rocPoints = props.data.fpr.map((fpr, i) => [fpr, props.data.tpr[i]])
  } else {
    console.warn('[ROCCurve] 数据格式不正确:', props.data)
    return
  }
  
  if (rocPoints.length === 0) {
    console.warn('[ROCCurve] ROC点数据为空')
    return
  }
  
  console.log('[ROCCurve] ROC点数量:', rocPoints.length)
  console.log('[ROCCurve] 前5个点:', rocPoints.slice(0, 5))
  
  // 确保数据是数值类型
  rocPoints = rocPoints.map(point => [
    typeof point[0] === 'number' ? point[0] : parseFloat(point[0]),
    typeof point[1] === 'number' ? point[1] : parseFloat(point[1])
  ])
  
  // 计算AUC值（如果后端没有提供）
  let aucValue = props.data.auc
  if (aucValue === undefined || aucValue === null) {
    // 使用梯形法则计算AUC
    aucValue = 0
    for (let i = 0; i < rocPoints.length - 1; i++) {
      const x1 = rocPoints[i][0]
      const y1 = rocPoints[i][1]
      const x2 = rocPoints[i + 1][0]
      const y2 = rocPoints[i + 1][1]
      aucValue += (x2 - x1) * (y1 + y2) / 2
    }
  }
  
  console.log('[ROCCurve] AUC值:', aucValue)
  
  const option = {
    title: {
      text: `ROC曲线 (AUC = ${aucValue.toFixed(4)})`,
      left: 'center',
      top: 10,
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        const point = params[0]
        if (point && point.value && Array.isArray(point.value)) {
          return `FPR: ${point.value[0].toFixed(4)}<br/>TPR: ${point.value[1].toFixed(4)}<br/>AUC: ${aucValue.toFixed(4)}`
        }
        return ''
      }
    },
    legend: {
      data: [`ROC曲线 (AUC = ${aucValue.toFixed(4)})`, '随机分类器'],
      top: 30
    },
    grid: {
      left: '10%',
      right: '10%',
      top: '20%',
      bottom: '10%'
    },
    xAxis: {
      type: 'value',
      name: '假正率 (FPR)',
      min: 0,
      max: 1,
      nameLocation: 'middle',
      nameGap: 30
    },
    yAxis: {
      type: 'value',
      name: '真正率 (TPR)',
      min: 0,
      max: 1,
      nameLocation: 'middle',
      nameGap: 50
    },
    series: [
      {
        name: `ROC曲线 (AUC = ${aucValue.toFixed(4)})`,
        type: 'line',
        data: rocPoints,
        smooth: true,
        itemStyle: {
          color: '#3b82f6'
        },
        areaStyle: {
          opacity: 0.3,
          color: '#3b82f6'
        },
        symbol: 'none'
      },
      {
        name: '随机分类器',
        type: 'line',
        data: [[0, 0], [1, 1]],
        lineStyle: {
          type: 'dashed',
          color: '#9ca3af',
          width: 2
        },
        symbol: 'none'
      }
    ]
  }
  
  try {
    chartInstance.setOption(option, true) // true 表示不合并，完全替换
    // 强制调整大小以确保图表正确显示
    setTimeout(() => {
      chartInstance?.resize()
    }, 50)
    console.log('[ROCCurve] 图表更新成功')
  } catch (error) {
    console.error('[ROCCurve] 图表更新失败:', error)
  }
}
</script>
