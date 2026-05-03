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
          <el-card shadow="hover" class="stat-card income-card">
            <div class="stat-title">收入总额</div>
            <div class="stat-value">
              ¥{{ summary?.income_total?.toFixed(2) || '0.00' }}
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card expense-card">
            <div class="stat-title">支出总额</div>
            <div class="stat-value">
              ¥{{ summary?.expense_total?.toFixed(2) || '0.00' }}
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card profit-card">
            <div class="stat-title">净利润</div>
            <div class="stat-value" :class="{ 'negative': summary?.net_profit < 0 }">
              ¥{{ summary?.net_profit?.toFixed(2) || '0.00' }}
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card total-card">
            <div class="stat-title">记录总数</div>
            <div class="stat-value">
              {{ pagination.total }}
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="收支类型">
          <el-select v-model="searchForm.entry_type" placeholder="全部" clearable style="width: 120px" @change="handleSearchChange">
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
            clearable
            @change="handleSearchChange"
          />
        </el-form-item>
        <el-form-item label="对账状态">
          <el-select v-model="searchForm.is_reconciled" placeholder="全部" clearable style="width: 120px" @change="handleSearchChange">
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
        ref="tableRef"
        :data="ledgers" 
        style="width: 100%" 
        v-loading="loading" 
        stripe
        @selection-change="handleSelectionChange"
        empty-text="暂无台账记录"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="ledger_no" label="台账编号" width="180" />
        <el-table-column prop="entry_type" label="收支类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getEntryTypeTagType(row.entry_type)" size="small">
              {{ getEntryTypeLabel(row.entry_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="entry_category" label="收支分类" width="120" />
        <el-table-column prop="amount" label="金额(元)" width="130" align="right">
          <template #default="{ row }">
            <span :class="getAmountClass(row.entry_type)">
              {{ getAmountPrefix(row.entry_type) }}{{ row.amount?.toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="reference_no" label="参考单号" width="170">
          <template #default="{ row }">
            <span v-if="row.reference_no">{{ row.reference_no }}</span>
            <span v-else style="color: #c0c4cc">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="accounting_period" label="会计期间" width="100" align="center" />
        <el-table-column prop="is_reconciled" label="对账状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_reconciled ? 'success' : 'warning'" size="small">
              {{ row.is_reconciled ? '已对账' : '未对账' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="transaction_date" label="交易日期" width="170">
          <template #default="{ row }">
            {{ formatDateTime(row.transaction_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column label="操作" width="80" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleViewDetail(row)">
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.per_page"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handlePageChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <el-dialog 
      v-model="detailDialogVisible" 
      title="台账详情" 
      width="600px"
      :close-on-click-modal="false"
    >
      <el-descriptions :column="2" border v-if="currentLedger">
        <el-descriptions-item label="台账编号">
          {{ currentLedger.ledger_no }}
        </el-descriptions-item>
        <el-descriptions-item label="收支类型">
          <el-tag :type="getEntryTypeTagType(currentLedger.entry_type)" size="small">
            {{ getEntryTypeLabel(currentLedger.entry_type) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="收支分类">
          {{ currentLedger.entry_category || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="金额">
          <span :class="getAmountClass(currentLedger.entry_type)" style="font-weight: bold; font-size: 16px">
            {{ getAmountPrefix(currentLedger.entry_type) }}¥{{ currentLedger.amount?.toFixed(2) }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="参考单号">
          {{ currentLedger.reference_no || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="会计期间">
          {{ currentLedger.accounting_period || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="对账状态">
          <el-tag :type="currentLedger.is_reconciled ? 'success' : 'warning'" size="small">
            {{ currentLedger.is_reconciled ? '已对账' : '未对账' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="对账时间">
          {{ formatDateTime(currentLedger.reconciled_at) || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="交易日期" :span="2">
          {{ formatDateTime(currentLedger.transaction_date) || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">
          {{ currentLedger.description || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentLedger.notes || '-' }}
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getLedgers, reconcileLedgers } from '@/api'
import dayjs from 'dayjs'

const tableRef = ref(null)
const loading = ref(false)
const ledgers = ref([])
const selectedLedgers = ref([])
const detailDialogVisible = ref(false)
const currentLedger = ref(null)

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

const formatDateTime = (datetime) => {
  if (!datetime) return ''
  return dayjs(datetime).format('YYYY-MM-DD HH:mm:ss')
}

const getEntryTypeLabel = (type) => {
  const labels = {
    income: '收入',
    expense: '支出',
    adjustment: '调整'
  }
  return labels[type] || type
}

const getEntryTypeTagType = (type) => {
  const types = {
    income: 'success',
    expense: 'danger',
    adjustment: 'warning'
  }
  return types[type] || 'info'
}

const getAmountPrefix = (type) => {
  return type === 'income' ? '+' : '-'
}

const getAmountClass = (type) => {
  return type === 'income' ? 'income-amount' : 'expense-amount'
}

const handleSearchChange = () => {
  pagination.page = 1
}

const resetSearch = () => {
  searchForm.entry_type = ''
  searchForm.accounting_period = ''
  searchForm.is_reconciled = null
  pagination.page = 1
  selectedLedgers.value = []
  if (tableRef.value) {
    tableRef.value.clearSelection()
  }
  fetchLedgers()
}

const handlePageChange = () => {
  selectedLedgers.value = []
  if (tableRef.value) {
    tableRef.value.clearSelection()
  }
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

const handleViewDetail = (row) => {
  currentLedger.value = row
  detailDialogVisible.value = true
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
      if (tableRef.value) {
        tableRef.value.clearSelection()
      }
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
  
  .stat-card {
    padding: 15px;
    color: #fff;
    border-radius: 8px;
    
    .stat-title {
      font-size: 14px;
      opacity: 0.9;
      margin-bottom: 8px;
    }
    
    .stat-value {
      font-size: 24px;
      font-weight: bold;
      
      &.negative {
        color: #ffd700;
      }
    }
  }
  
  .income-card {
    background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  }
  
  .expense-card {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  }
  
  .profit-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }
  
  .total-card {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  }
  
  .income-amount {
    color: #67c23a;
    font-weight: bold;
  }
  
  .expense-amount {
    color: #f56c6c;
    font-weight: bold;
  }
}
</style>
