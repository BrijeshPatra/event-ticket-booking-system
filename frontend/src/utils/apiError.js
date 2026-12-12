export function getApiError(error, fallback) {
  const detail = error.response?.data?.detail

  if (typeof detail === 'string') {
    return detail
  }

  if (Array.isArray(detail)) {
    return 'Please check the information you entered.'
  }

  return fallback
}