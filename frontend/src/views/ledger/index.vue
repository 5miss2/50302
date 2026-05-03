<template>
  <div class="ledger-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>台账管理</span>
          <el-button type="primary" @click="handleReconcile" :disabled="selectedLedgers.length === 0">
            <el-icon><Check /></el-icon> 对账 ({{ selectedLedgers.length }})
          </el-button>
        </div>
      </template>
      
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="6">
          <el-card shadow="hover" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); color: #fff">
            <div style="font-size: 14px; opacity: 0.9">收入总额</div>
            <div style="font-size: 24px; font-weight: bold; margin-top: 10px">
              ¥{{ summary?.income_total?.toFixed(2) || '0.00' }}
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: #fff">
            <div style="font-size: 14px; opacity: 0.9">支出总额</div>
            <div style="font-size: 24px; font-weight: bold; margin-top: 10px">
              ¥{{ summary?.expense_total?.toFixed(2) || '0.00' }}
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #fff">
            <div style="font-size: 14px; opacity: 0.9">净利润</div>
            <div style="font-size: 24px; font-weight: bold; margin-top: 10px">
              ¥{{ summary?.net_profit?.toFixed(2) || '0.00' }}
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); color: #fff">
            <div style="font-size: 14px; opacity: 0.9">未对账笔数</div>
            <div style="font-size: 24px; font-weight: bold; margin-top: 10px">
              {{ unReconciledCount }}
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="收支类型">
          <el-select v-model="searchForm.entry_type" placeholder="全部" clearable style="width: 120px">
            <el-option label="收入" value="income" />
            <el-option label="支出" value="expense" />
            <el-option label="调整" value="adjustment" />
          </el-select>
        </el-form-item>
        <el-form-item label="会计期间">
          <el-date-picker
            v-model="searchForm.accounting_period"
            type="month"
            placeholder="选择会计期间"
            value-format="YYYY-MM"
            style="width: 180px"
          />
        </el-form-item>
        <el-form-item label="对账状态">
          <el-select v-model="searchForm.is_reconciled" placeholder="全部" clearable style="width: 120px">
            <el-option label="已对账" :value="true" />
            <el-option label="未对账" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchLedgers">
            <el-icon><Search /></el-icon> 查询
          </el-button>
          <el-button @click="resetSearch">
            <el-icon><Refresh /></el-icon> 重置
          </el-button>
        </el-form-item>
      </el-form>

      <el-table 
        :data="ledgers" 
        style="width: 100%" 
        v-loading="loading" 
        stripe
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="ledger_no" label="台账编号" width="180" />
        <el-table-column prop="entry_type" label="收支类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.entry_type === 'income' ? 'success' : row.entry_type === 'expense' ? 'danger' : 'warning'">
              {{ row.entry_type === 'income' ? '收入' : row.entry_type === 'expense' ? '支出' : '调整' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="entry_category" label="收支分类" width="120" />
        <el-table-column prop="amount" label="金额(元)" width="120">
          <template #default="{ row }">
            <span :style="{ color: row.entry_type === 'income' ? '#67c23a' : '#f56c6c', fontWeight: 'bold' }">
              {{ row.entry_type === 'income' ? '+' : '-' }}{{ row.amount?.toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="reference_no" label="参考单号" width="180">
          <template #default="{ row }">
            {{ row.reference_no || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="accounting_period" label="会计期间" width="100" />
        <el-table-column prop="is_reconciled" label="对账状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_reconciled ? 'success' : 'warning'">
              {{ row.is_reconciled ? '已对账' : '未对账' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="transaction_date" label="交易日期" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.transaction_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.per_page"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchLedgers"
        @current-change="fetchLedgers"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getLedgers, reconcileLedgers } from '@/api'
import dayjs from 'dayjs'

const loading = ref(false)
const ledgers = ref([])
const selectedLedgers = ref([])
const summary = ref({
  income_total: 0,
  expense_total: 0,
  net_profit: 0
})

const searchForm = reactive({
  entry_type: '',
  accounting_period: '',
  is_reconciled: null
})

const pagination = reactive({
  page: 1,
  per_page: 20,
  total: 0
})

const unReconciledCount = computed(() => {
  return ledgers.value.filter(l => !l.is_reconciled).length
})

const formatDateTime = (datetime) => {
  if (!datetime) return ''
  return dayjs(datetime).format('YYYY-MM-DD HH:mm:ss')
}

const resetSearch = () => {
  searchForm.entry_type = ''
  searchForm.accounting_period = ''
  searchForm.is_reconciled = null
  pagination.page = 1
  fetchLedgers()
}

const fetchLedgers = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.per_page,
      ...searchForm
    }
    if (!params.entry_type) delete params.entry_type
    if (!params.accounting_period) delete params.accounting_period
    if (params.is_reconciled === null) delete params.is_reconciled
    
    const response = await getLedgers(params)
    ledgers.value = response.data.items
    pagination.total = response.data.total
    if (response.data.summary) {
      summary.value = response.data.summary
    }
  } catch (error) {
    ElMessage.error('获取台账数据失败')
  } finally {
    loading.value = false
  }
}

const handleSelectionChange = (selection) => {
  selectedLedgers.value = selection
}

const handleReconcile = () => {
  const unReconciled = selectedLedgers.value.filter(l => !l.is_reconciled)
  if (unReconciled.length === 0) {
    ElMessage.warning('选中的记录都已对账')
    return
  }
  
  ElMessageBox.confirm(
    `确定要对选中的 ${unReconciled.length} 条记录进行对账吗？`,
    '确认对账',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      const ids = unReconciled.map(l => l.id)
      await reconcileLedgers({ ledger_ids: ids })
      ElMessage.success(`成功对账 ${ids.length} 条记录`)
      fetchLedgers()
      selectedLedgers.value = []
    } catch (error) {
      // 错误已在拦截器中处理
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchLedgers()
})
</script>

<style lang="scss" scoped>
.ledger-container {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .search-form {
    margin-bottom: 20px;
  }
}
</style>
