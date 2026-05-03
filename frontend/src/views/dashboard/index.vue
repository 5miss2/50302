<template>
  <div class="dashboard-container">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon income">
              <el-icon size="32"><Money /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ formatCurrency(stats.today?.amount || 0) }}</div>
              <div class="stat-label">今日交易额</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon weight">
              <el-icon size="32"><ScaleToOriginal /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ formatWeight(stats.today?.weight || 0) }}</div>
              <div class="stat-label">今日收购重量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon count">
              <el-icon size="32"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.today?.count || 0 }}</div>
              <div class="stat-label">今日交易笔数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon pending">
              <el-icon size="32"><Clock /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.pending?.weigh_count || 0 }}</div>
              <div class="stat-label">待处理过磅</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近交易记录</span>
              <el-button type="primary" link @click="$router.push('/transaction')">
                查看全部 <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </template>
          <el-table :data="recentTransactions" style="width: 100%" v-loading="loading">
            <el-table-column prop="transaction_no" label="交易单号" width="180" />
            <el-table-column prop="weight" label="重量(kg)" width="100">
              <template #default="{ row }">
                {{ row.weight?.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="unit_price" label="单价(元/kg)" width="120">
              <template #default="{ row }">
                {{ row.unit_price?.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="actual_amount" label="实付金额(元)" width="120">
              <template #default="{ row }">
                <span style="color: #f56c6c; font-weight: bold">
                  -{{ row.actual_amount?.toFixed(2) }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="payment_method" label="支付方式" width="100">
              <template #default="{ row }">
                <el-tag>{{ getPaymentMethodLabel(row.payment_method) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="transaction_time" label="交易时间" width="180">
              <template #default="{ row }">
                {{ formatDateTime(row.transaction_time) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" size="large" style="width: 100%; margin-bottom: 15px" @click="$router.push('/weighing')">
              <el-icon><Plus /></el-icon> 新建过磅
            </el-button>
            <el-button type="success" size="large" style="width: 100%; margin-bottom: 15px" @click="$router.push('/transaction')">
              <el-icon><Money /></el-icon> 交易结算
            </el-button>
            <el-button type="warning" size="large" style="width: 100%" @click="$router.push('/vehicles')">
              <el-icon><Van /></el-icon> 车辆登记
            </el-button>
          </div>
        </el-card>
        
        <el-card style="margin-top: 20px">
          <template #header>
            <span>待处理事项</span>
          </template>
          <div class="pending-list">
            <div class="pending-item">
              <el-badge :value="stats.pending?.weigh_count || 0" class="item">
                <span>待完成过磅</span>
              </el-badge>
            </div>
            <div class="pending-item">
              <el-badge :value="stats.pending?.unpaid_count || 0" class="item">
                <span>待付款交易</span>
              </el-badge>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardStats } from '@/api'
import dayjs from 'dayjs'

const loading = ref(false)
const stats = ref({
  today: {
    amount: 0,
    weight: 0,
    count: 0
  },
  pending: {
    weigh_count: 0,
    unpaid_count: 0
  }
})
const recentTransactions = ref([])

const formatCurrency = (value) => {
  return `¥${value.toFixed(2)}`
}

const formatWeight = (value) => {
  if (value >= 1000) {
    return `${(value / 1000).toFixed(2)} 吨`
  }
  return `${value.toFixed(2)} kg`
}

const formatDateTime = (datetime) => {
  if (!datetime) return ''
  return dayjs(datetime).format('YYYY-MM-DD HH:mm:ss')
}

const getPaymentMethodLabel = (method) => {
  const labels = {
    cash: '现金',
    bank: '银行转账',
    wechat: '微信支付',
    alipay: '支付宝'
  }
  return labels[method] || method
}

const fetchDashboardStats = async () => {
  loading.value = true
  try {
    const response = await getDashboardStats()
    stats.value = response.data
    recentTransactions.value = response.data.recent_transactions || []
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchDashboardStats()
})
</script>

<style lang="scss" scoped>
.dashboard-container {
  .stat-card {
    .stat-content {
      display: flex;
      align-items: center;
      
      .stat-icon {
        width: 60px;
        height: 60px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        
        &.income {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        &.weight {
          background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }
        &.count {
          background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        &.pending {
          background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        }
      }
      
      .stat-info {
        margin-left: 20px;
        
        .stat-value {
          font-size: 24px;
          font-weight: bold;
          color: #333;
        }
        
        .stat-label {
          font-size: 14px;
          color: #999;
          margin-top: 5px;
        }
      }
    }
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .quick-actions {
    .el-button {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 5px;
    }
  }
  
  .pending-list {
    .pending-item {
      padding: 15px 0;
      border-bottom: 1px solid #eee;
      
      &:last-child {
        border-bottom: none;
      }
    }
  }
}
</style>
