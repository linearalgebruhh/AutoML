<template>
  <div class="min-h-screen bg-gray-100 flex items-center justify-center">
    <div class="bg-white rounded-lg shadow-lg p-8 max-w-md w-full">
      <h1 class="text-3xl font-bold text-center text-gray-900 mb-6">
        AutoML 平台
      </h1>
      
      <div class="space-y-4">
        <div class="p-4 bg-blue-50 rounded-lg">
          <h2 class="font-semibold text-blue-900">前端状态</h2>
          <p class="text-blue-700">✅ Vue 3 正常运行</p>
        </div>
        
        <div class="p-4 bg-green-50 rounded-lg">
          <h2 class="font-semibold text-green-900">样式系统</h2>
          <p class="text-green-700">✅ Tailwind CSS 正常工作</p>
        </div>
        
        <div class="p-4 bg-purple-50 rounded-lg">
          <h2 class="font-semibold text-purple-900">测试按钮</h2>
          <button 
            @click="handleClick"
            class="w-full px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 transition-colors"
          >
            点击测试
          </button>
        </div>
        
        <div v-if="clickCount > 0" class="p-4 bg-yellow-50 rounded-lg">
          <h2 class="font-semibold text-yellow-900">交互测试</h2>
          <p class="text-yellow-700">✅ 已点击 {{ clickCount }} 次</p>
        </div>
      </div>
      
      <div class="mt-6 text-center text-gray-600">
        <p>如果看到这个页面，说明前端正常运行！</p>
        <p class="text-sm mt-2">访问: http://localhost:5173</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const clickCount = ref(0)

const handleClick = () => {
  clickCount.value++
  console.log('按钮被点击了', clickCount.value, '次')
}
</script>
