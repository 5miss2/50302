import request from '@/utils/request'

export function getDashboardStats() {
  return request({
    url: '/statistics/dashboard',
    method: 'get'
  })
}

export function getCategories(params = {}) {
  return request({
    url: '/categories',
    method: 'get',
    params
  })
}

export function getCategory(id) {
  return request({
    url: `/categories/${id}`,
    method: 'get'
  })
}

export function createCategory(data) {
  return request({
    url: '/categories',
    method: 'post',
    data
  })
}

export function updateCategory(id, data) {
  return request({
    url: `/categories/${id}`,
    method: 'put',
    data
  })
}

export function deleteCategory(id) {
  return request({
    url: `/categories/${id}`,
    method: 'delete'
  })
}

export function getVehicles(params = {}) {
  return request({
    url: '/vehicles',
    method: 'get',
    params
  })
}

export function getVehicle(id) {
  return request({
    url: `/vehicles/${id}`,
    method: 'get'
  })
}

export function getVehicleByPlate(plate) {
  return request({
    url: `/vehicles/plate/${plate}`,
    method: 'get'
  })
}

export function createVehicle(data) {
  return request({
    url: '/vehicles',
    method: 'post',
    data
  })
}

export function updateVehicle(id, data) {
  return request({
    url: `/vehicles/${id}`,
    method: 'put',
    data
  })
}

export function deleteVehicle(id) {
  return request({
    url: `/vehicles/${id}`,
    method: 'delete'
  })
}

export function getWeightRecords(params = {}) {
  return request({
    url: '/weight-records',
    method: 'get',
    params
  })
}

export function getWeightRecord(id) {
  return request({
    url: `/weight-records/${id}`,
    method: 'get'
  })
}

export function createWeightRecord(data) {
  return request({
    url: '/weight-records',
    method: 'post',
    data
  })
}

export function completeWeightRecord(id, data) {
  return request({
    url: `/weight-records/${id}/complete`,
    method: 'post',
    data
  })
}

export function getTransactions(params = {}) {
  return request({
    url: '/transactions',
    method: 'get',
    params
  })
}

export function getTransaction(id) {
  return request({
    url: `/transactions/${id}`,
    method: 'get'
  })
}

export function createTransaction(data) {
  return request({
    url: '/transactions',
    method: 'post',
    data
  })
}

export function getLedgers(params = {}) {
  return request({
    url: '/ledgers',
    method: 'get',
    params
  })
}

export function getLedger(id) {
  return request({
    url: `/ledgers/${id}`,
    method: 'get'
  })
}

export function reconcileLedgers(data) {
  return request({
    url: '/ledgers/reconcile',
    method: 'post',
    data
  })
}

export function getImpurityRules(params = {}) {
  return request({
    url: '/impurity-rules',
    method: 'get',
    params
  })
}

export function getImpurityRule(id) {
  return request({
    url: `/impurity-rules/${id}`,
    method: 'get'
  })
}

export function createImpurityRule(data) {
  return request({
    url: '/impurity-rules',
    method: 'post',
    data
  })
}
