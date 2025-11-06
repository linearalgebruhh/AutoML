<template>
  <div class="bg-white rounded-lg shadow p-6">
    <h2 class="text-lg font-semibold text-gray-900 mb-4">数据分割设置</h2>
    
    <div class="space-y-4">
      <!-- 训练集比例 -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          训练集比例: {{ splitRatios.train * 100 }}%
        </label>
        <input 
          type="range" 
          min="0.5" 
          max="0.9" 
          step="0.05"
          :value="splitRatios.train"
          @input="updateTrainRatio"
          class="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
        >
      </div>

      <!-- 验证集比例 -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          验证集比例: {{ splitRatios.val * 100 }}%
        </label>
        <input 
          type="range" 
          min="0.05" 
          max="0.3" 
          step="0.05"
          :value="splitRatios.val"
          @input="updateValRatio"
          class="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
        >
      </div>

      <!-- 测试集比例 -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          测试集比例: {{ splitRatios.test * 100 }}%
        </label>
        <input 
          type="range" 
          min="0.1" 
          max="0.4" 
          step="0.05"
          :value="splitRatios.test"
          @input="updateTestRatio"
          class="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
        >
      </div>

      <!-- 随机种子 -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-2">
          随机种子: {{ randomSeed }}
        </label>
        <input 
          type="number" 
          :value="randomSeed"
          @input="updateRandomSeed"
          min="0"
          max="9999"
          class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
      </div>

      <!-- 是否打乱数据 -->
      <div class="flex items-center">
        <input 
          type="checkbox" 
          id="shuffle"
          :checked="shuffle"
          @change="updateShuffle"
          class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
        >
        <label for="shuffle" class="ml-2 block text-sm text-gray-700">
          打乱数据顺序
        </label>
      </div>

      <!-- 分割比例验证 -->
      <div v-if="!isValidSplit" class="text-sm text-red-600 bg-red-50 p-3 rounded-md">
        分割比例总和必须等于100%
      </div>

      <!-- 分割比例可视化 -->
      <div class="mt-4">
        <h3 class="text-sm font-medium text-gray-700 mb-2">分割比例预览</h3>
        <div class="flex h-4 bg-gray-200 rounded-lg overflow-hidden">
          <div 
            class="bg-blue-500" 
            :style="{ width: `${splitRatios.train * 100}%` }"
            title="训练集"
          ></div>
          <div 
            class="bg-green-500" 
            :style="{ width: `${splitRatios.val * 100}%` }"
            title="验证集"
          ></div>
          <div 
            class="bg-red-500" 
            :style="{ width: `${splitRatios.test * 100}%` }"
            title="测试集"
          ></div>
        </div>
        <div class="flex justify-between text-xs text-gray-500 mt-1">
          <span>训练 {{ Math.round(splitRatios.train * 100) }}%</span>
          <span>验证 {{ Math.round(splitRatios.val * 100) }}%</span>
          <span>测试 {{ Math.round(splitRatios.test * 100) }}%</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

// Props
const props = defineProps({
  splitRatios: {
    type: Object,
    required: true
  },
  randomSeed: {
    type: Number,
    required: true
  },
  shuffle: {
    type: Boolean,
    required: true
  }
})

// Emits
const emit = defineEmits(['update:splitRatios', 'update:randomSeed', 'update:shuffle'])

// 计算属性
const isValidSplit = computed(() => {
  const total = props.splitRatios.train + props.splitRatios.val + props.splitRatios.test
  return Math.abs(total - 1.0) < 0.001
})

// 方法
const updateTrainRatio = (event) => {
  const newValue = parseFloat(event.target.value)
  const newRatios = { ...props.splitRatios, train: newValue }
  
  // 自动调整其他比例
  const remaining = 1.0 - newValue
  const valRatio = Math.min(props.splitRatios.val, remaining * 0.5)
  const testRatio = remaining - valRatio
  
  newRatios.val = Math.max(0.05, valRatio)
  newRatios.test = Math.max(0.1, testRatio)
  
  emit('update:splitRatios', newRatios)
}

const updateValRatio = (event) => {
  const newValue = parseFloat(event.target.value)
  const newRatios = { ...props.splitRatios, val: newValue }
  
  // 自动调整测试集比例
  const remaining = 1.0 - props.splitRatios.train - newValue
  newRatios.test = Math.max(0.1, remaining)
  
  emit('update:splitRatios', newRatios)
}

const updateTestRatio = (event) => {
  const newValue = parseFloat(event.target.value)
  const newRatios = { ...props.splitRatios, test: newValue }
  
  // 自动调整验证集比例
  const remaining = 1.0 - props.splitRatios.train - newValue
  newRatios.val = Math.max(0.05, remaining)
  
  emit('update:splitRatios', newRatios)
}

const updateRandomSeed = (event) => {
  const newValue = parseInt(event.target.value) || 0
  emit('update:randomSeed', newValue)
}

const updateShuffle = (event) => {
  emit('update:shuffle', event.target.checked)
}
</script>