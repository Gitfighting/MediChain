/** 环境变量配置 */
export const config = {
  API_BASE_URL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  TIMEOUT: 30000,
  RETRY_COUNT: 3,
  DEBUG: import.meta.env.DEV
}

export default config
