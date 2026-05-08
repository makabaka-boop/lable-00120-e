import axios from 'axios'

const instance = axios.create({
  baseURL: '/api',
  withCredentials: true, // 支持 session cookie
  timeout: 10000
})

// 响应拦截器 - 处理统一响应格式
instance.interceptors.response.use(
  (response) => {
    const data = response.data
    // 如果是新格式响应，提取 data 字段
    if (data && typeof data === 'object' && 'error' in data && 'data' in data) {
      if (data.error) {
        return Promise.reject(new Error(data.message || '请求失败'))
      }
      response.data = data.data
    }
    return response
  },
  (error) => {
    // 处理错误响应
    if (error.response?.data?.message) {
      error.message = error.response.data.message
    }
    return Promise.reject(error)
  }
)

export default instance
