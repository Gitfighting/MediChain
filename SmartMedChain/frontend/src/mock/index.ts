import Mock from 'mockjs'

// 模拟患者生命体征数据
Mock.mock('/api/patient/vitals', 'get', () => {
  return {
    code: 0,
    data: {
      heartRate: Mock.Random.integer(60, 100),
      bloodPressure: `${Mock.Random.integer(110, 130)}/${Mock.Random.integer(70, 85)}`,
      temperature: (36 + Math.random() * 1).toFixed(1),
      oxygen: Mock.Random.integer(95, 100),
      respiratoryRate: Mock.Random.integer(12, 20),
      timestamp: new Date().toISOString()
    }
  }
})

// 模拟历史医疗记录
Mock.mock('/api/patient/records', 'get', () => {
  return {
    code: 0,
    data: [
      {
        id: '1',
        date: '2024-12-20',
        type: '常规检查',
        notes: '检查结果正常'
      },
      {
        id: '2',
        date: '2024-12-15',
        type: '血液检查',
        notes: '血糖水平正常'
      },
      {
        id: '3',
        date: '2024-12-10',
        type: '心电图',
        notes: '心律规则'
      }
    ]
  }
})

// 模拟医学知识库搜索结果
Mock.mock(/\/api\/knowledge\/search/, 'post', (options) => {
  const query = JSON.parse(options.body).query
  return {
    code: 0,
    data: [
      {
        id: '1',
        title: '心率变异性评估',
        source: '临床心脏病学指南',
        page: 42,
        relevance: 0.95,
        content: 'HRV 是指相邻心拍之间时间间隔的变化...'
      },
      {
        id: '2',
        title: '高血压管理',
        source: '内科学第14版',
        page: 156,
        relevance: 0.87,
        content: '高血压定义为收缩压≥140 mmHg...'
      }
    ]
  }
})

export default Mock
