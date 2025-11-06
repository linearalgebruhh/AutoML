import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

export const useMLStore = defineStore('ml', () => {
  // 状态
  const datasets = ref({})
  const currentDataset = ref(null)
  const selectedFeatures = ref([])
  const selectedLabel = ref('')
  const currentAlgorithm = ref('')
  const hyperparams = ref({})
  const trainingJobs = ref({})
  const currentTrainingId = ref('')
  const visualizationData = ref({})
  const realTimeMode = ref(false)
  
  // 计算属性
  const availableAlgorithms = computed(() => {
    if (!currentDataset.value) return []
    
    const taskType = currentDataset.value.task_type
    const algorithms = {
      'classification': [
        { id: 'logistic_regression', name: '逻辑回归', params: { max_iter: 1000, C: 1.0 } },
        { id: 'svm', name: '支持向量机', params: { C: 1.0, kernel: 'rbf' } },
        { id: 'knn', name: 'K近邻', params: { n_neighbors: 5 } },
        { id: 'decision_tree', name: '决策树', params: { max_depth: null, min_samples_split: 2 } },
        { id: 'random_forest', name: '随机森林', params: { n_estimators: 100, max_depth: null } },
        { id: 'naive_bayes', name: '朴素贝叶斯', params: {} },
        { id: 'gradient_boosting', name: '梯度提升', params: { n_estimators: 100, learning_rate: 0.1 } }
      ],
      'regression': [
        { id: 'linear_regression', name: '线性回归', params: {} },
        { id: 'svr', name: '支持向量回归', params: { C: 1.0, kernel: 'rbf' } },
        { id: 'knn_regressor', name: 'K近邻回归', params: { n_neighbors: 5 } },
        { id: 'decision_tree_regressor', name: '决策树回归', params: { max_depth: null } },
        { id: 'random_forest_regressor', name: '随机森林回归', params: { n_estimators: 100 } },
        { id: 'gradient_boosting_regressor', name: '梯度提升回归', params: { n_estimators: 100, learning_rate: 0.1 } }
      ],
      'clustering': [
        { id: 'kmeans', name: 'K-Means聚类', params: { n_clusters: 3 } },
        { id: 'dbscan', name: 'DBSCAN聚类', params: { eps: 0.5, min_samples: 5 } }
      ],
      'text_classification': [
        { id: 'naive_bayes', name: '朴素贝叶斯', params: {} },
        { id: 'logistic_regression', name: '逻辑回归', params: { max_iter: 1000, C: 1.0 } },
        { id: 'svm', name: '支持向量机', params: { C: 1.0, kernel: 'rbf' } },
        { id: 'random_forest', name: '随机森林', params: { n_estimators: 100 } }
      ],
      'reinforcement_learning': [
        { id: 'q_learning', name: 'Q-Learning', params: { learning_rate: 0.1, discount_factor: 0.9, epsilon: 0.1 } },
        { id: 'dqn', name: '深度Q网络', params: { learning_rate: 0.001, discount_factor: 0.95, epsilon: 0.1 } }
      ]
    }
    return algorithms[taskType] || []
  })
  
  const currentTraining = computed(() => {
    return currentTrainingId.value ? trainingJobs.value[currentTrainingId.value] : null
  })
  
  // 动作
  async function loadDatasets() {
    try {
      const response = await axios.get('/api/datasets')
      datasets.value = response.data
    } catch (error) {
      console.error('加载数据集失败:', error)
    }
  }
  
  async function uploadDataset(file) {
    try {
      const formData = new FormData()
      formData.append('file', file)
      
      const response = await axios.post('/api/datasets/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      
      datasets.value[response.data.dataset_id] = response.data.dataset_info
      return response.data
    } catch (error) {
      console.error('上传数据集失败:', error)
      throw error
    }
  }
  
  function selectDataset(datasetId) {
    currentDataset.value = datasets.value[datasetId]
    selectedFeatures.value = currentDataset.value.features.filter(f => f !== currentDataset.value.target_column)
    selectedLabel.value = currentDataset.value.target_column || ''
    currentAlgorithm.value = ''
    hyperparams.value = {}
  }
  
  function selectAlgorithm(algorithmId) {
    currentAlgorithm.value = algorithmId
    const algorithm = availableAlgorithms.value.find(a => a.id === algorithmId)
    if (algorithm) {
      hyperparams.value = { ...algorithm.params }
    }
  }
  
  function updateHyperparam(key, value) {
    hyperparams.value[key] = value
  }
  
  async function startTraining() {
    if (!currentDataset.value || !currentAlgorithm.value) {
      throw new Error('请选择数据集和算法')
    }
    
    try {
      const request = {
        dataset_id: currentDataset.value.id,
        features: selectedFeatures.value,
        label: selectedLabel.value,
        split_ratios: { train: 0.7, val: 0.15, test: 0.15 },
        algorithm: currentAlgorithm.value,
        hyperparams: hyperparams.value,
        random_seed: 42,
        shuffle: true
      }
      
      const response = await axios.post('/api/train', request)
      currentTrainingId.value = response.data.training_id
      trainingJobs.value[response.data.training_id] = response.data
      
      return response.data
    } catch (error) {
      console.error('开始训练失败:', error)
      throw error
    }
  }
  
  async function checkTrainingStatus(trainingId) {
    try {
      const response = await axios.get(`/api/train/${trainingId}/status`)
      trainingJobs.value[trainingId] = response.data
      
      if (response.data.status === 'completed' && response.data.visualization_data) {
        visualizationData.value = response.data.visualization_data
      }
      
      return response.data
    } catch (error) {
      console.error('检查训练状态失败:', error)
      throw error
    }
  }
  
  async function getVisualizationData(trainingId) {
    try {
      const response = await axios.get(`/api/train/${trainingId}/visual`)
      visualizationData.value = response.data
      return response.data
    } catch (error) {
      console.error('获取可视化数据失败:', error)
      throw error
    }
  }
  
  return {
    // 状态
    datasets,
    currentDataset,
    selectedFeatures,
    selectedLabel,
    currentAlgorithm,
    hyperparams,
    trainingJobs,
    currentTrainingId,
    visualizationData,
    realTimeMode,
    
    // 计算属性
    availableAlgorithms,
    currentTraining,
    
    // 动作
    loadDatasets,
    uploadDataset,
    selectDataset,
    selectAlgorithm,
    updateHyperparam,
    startTraining,
    checkTrainingStatus,
    getVisualizationData
  }
})
