<template>
  <div class="transaction-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>交易结算</span>
        </div>
      </template>
      
      <el-tabs v-model="activeTab">
        <el-tab-pane label="待结算" name="pending">
          <el-table :data="pendingWeightRecords" style="width: 100%" v-loading="loading" stripe>
            <el-table-column prop="record_no" label="过磅单号" width="180" />
            <el-table-column prop="gross_weight" label="毛重(kg)" width="100">
              <template #default="{ row }">{{ row.gross_weight?.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="tare_weight" label="皮重(kg)" width="100">
              <template #default="{ row }">{{ row.tare_weight?.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="actual_weight" label="结算重量(kg)" width="120">
              <template #default="{ row }">
                <span style="font-weight: bold; color: #409EFF">{{ row.actual_weight?.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button type="primary" link @click="handleSettle(row)">
                  去结算
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="!loading && pendingWeightRecords.length === 0" description="暂无待结算的过磅记录" />
        </el-tab-pane>
        
        <el-tab-pane label="交易记录" name="history">
          <el-form :inline="true" :model="searchForm" class="search-form">
            <el-form-item label="交易单号">
              <el-input v-model="searchForm.transaction_no" placeholder="请输入交易单号" clearable style="width: 180px" />
            </el-form-item>
            <el-form-item label="支付状态">
              <el-select v-model="searchForm.payment_status" placeholder="全部" clearable style="width: 120px">
                <el-option label="未付款" value="unpaid" />
                <el-option label="已付款" value="paid" />
              </el-select>
            </el-form-item>
            <el-form-item label="开始日期">
              <el-date-picker
                v-model="searchForm.start_date"
                type="date"
                placeholder="选择开始日期"
                value-format="YYYY-MM-DD"
              />
            </el-form-item>
            <el-form-item label="结束日期">
              <el-date-picker
                v-model="searchForm.end_date"
                type="date"
                placeholder="选择结束日期"
                value-format="YYYY-MM-DD"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="fetchTransactions">
                <el-icon><Search /></el-icon> 查询
              </el-button>
              <el-button @click="resetSearch">
                <el-icon><Refresh /></el-icon> 重置
              </el-button>
            </el-form-item>
          </el-form>

          <el-table :data="transactions" style="width: 100%" v-loading="loading" stripe>
            <el-table-column prop="transaction_no" label="交易单号" width="180" />
            <el-table-column prop="weight" label="重量(kg)" width="100">
              <template #default="{ row }">{{ row.weight?.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="unit_price" label="单价(元/kg)" width="120">
              <template #default="{ row }">{{ row.unit_price?.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="actual_amount" label="实付金额(元)" width="120">
              <template #default="{ row }">
                <span style="color: #f56c6c; font-weight: bold">-{{ row.actual_amount?.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="payment_method" label="支付方式" width="100">
              <template #default="{ row }">
                <el-tag>{{ getPaymentMethodLabel(row.payment_method) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="payment_status" label="支付状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.payment_status === 'paid' ? 'success' : 'warning'">
                  {{ row.payment_status === 'paid' ? '已付款' : '未付款' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="transaction_time" label="交易时间" width="180">
              <template #default="{ row }">{{ formatDateTime(row.transaction_time) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-button type="primary" link @click="handleViewDetail(row)">详情</el-button>
                <el-button type="success" link @click="handlePrint(row)">打印</el-button>
              </template>
            </el-table-column>
          </el-table>

          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.per_page"
            :page-sizes="[10, 20, 50, 100]"
            :total="pagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="fetchTransactions"
            @current-change="fetchTransactions"
            style="margin-top: 20px; justify-content: flex-end"
          />
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog v-model="settleDialogVisible" title="交易结算" width="700px">
      <el-descriptions :column="2" border v-if="settleData">
        <el-descriptions-item label="过磅单号">{{ settleData.record_no }}</el-descriptions-item>
        <el-descriptions-item label="毛重">{{ settleData.gross_weight?.toFixed(2) }} kg</el-descriptions-item>
        <el-descriptions-item label="皮重">{{ settleData.tare_weight?.toFixed(2) }} kg</el-descriptions-item>
        <el-descriptions-item label="净重">{{ settleData.net_weight?.toFixed(2) }} kg</el-descriptions-item>
        <el-descriptions-item label="杂质率">{{ settleData.impurity_rate?.toFixed(2) }}%</el-descriptions-item>
        <el-descriptions-item label="杂质重量">{{ settleData.impurity_weight?.toFixed(2) }} kg</el-descriptions-item>
        <el-descriptions-item label="结算重量" :span="2">
          <span style="font-weight: bold; color: #409EFF; font-size: 16px">
            {{ settleData.actual_weight?.toFixed(2) }} kg
          </span>
        </el-descriptions-item>
      </el-descriptions>
      
      <el-divider>结算信息</el-divider>
      
      <el-form ref="settleFormRef" :model="settleForm" :rules="settleRules" label-width="100px">
        <el-form-item label="废品品类">
          <el-select v-model="settleForm.category_id" placeholder="请选择品类" style="width: 100%" @change="handleCategorySelect">
            <el-option
              v-for="category in categoryOptions"
              :key="category.id"
              :label="`${category.name} (${category.base_price}元/kg)`"
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="单价(元/kg)" prop="unit_price">
          <el-input-number v-model="settleForm.unit_price" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="基础金额(元)">
          <el-input :value="baseAmount?.toFixed(2)" disabled />
        </el-form-item>
        <el-form-item label="杂质扣减(元)">
          <el-input :value="impurityDeduction?.toFixed(2)" disabled />
        </el-form-item>
        <el-form-item label="其他扣减(元)" prop="other_deduction">
          <el-input-number v-model="settleForm.other_deduction" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="应付金额(元)">
          <el-input :value="totalAmount?.toFixed(2)" disabled style="font-weight: bold; font-size: 16px; color: #f56c6c" />
        </el-form-item>
        <el-form-item label="实付金额(元)" prop="actual_amount">
          <el-input-number v-model="settleForm.actual_amount" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="支付方式" prop="payment_method">
          <el-radio-group v-model="settleForm.payment_method">
            <el-radio value="cash">现金</el-radio>
            <el-radio value="bank">银行转账</el-radio>
            <el-radio value="wechat">微信支付</el-radio>
            <el-radio value="alipay">支付宝</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="settleForm.notes" type="textarea" :rows="2" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="settleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSettleSubmit">
          确认结算
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailDialogVisible" title="交易详情" width="600px">
      <el-descriptions :column="2" border v-if="currentTransaction">
        <el-descriptions-item label="交易单号">{{ currentTransaction.transaction_no }}</el-descriptions-item>
        <el-descriptions-item label="过磅单号">{{ currentTransaction.weight_record_id }}</el-descriptions-item>
        <el-descriptions-item label="重量">{{ currentTransaction.weight?.toFixed(2) }} kg</el-descriptions-item>
        <el-descriptions-item label="单价">{{ currentTransaction.unit_price?.toFixed(2) }} 元/kg</el-descriptions-item>
        <el-descriptions-item label="基础金额">{{ currentTransaction.base_amount?.toFixed(2) }} 元</el-descriptions-item>
        <el-descriptions-item label="杂质扣减">{{ currentTransaction.impurity_deduction?.toFixed(2) }} 元</el-descriptions-item>
        <el-descriptions-item label="其他扣减">{{ currentTransaction.other_deduction?.toFixed(2) }} 元</el-descriptions-item>
        <el-descriptions-item label="税额">{{ currentTransaction.tax_amount?.toFixed(2) }} 元</el-descriptions-item>
        <el-descriptions-item label="应付金额" :span="2">
          <span style="font-weight: bold; color: #409EFF; font-size: 18px">
            {{ currentTransaction.total_amount?.toFixed(2) }} 元
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="实付金额">
          <span style="color: #f56c6c; font-weight: bold">
            -{{ currentTransaction.actual_amount?.toFixed(2) }} 元
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="支付方式">
          <el-tag>{{ getPaymentMethodLabel(currentTransaction.payment_method) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="支付状态">
          <el-tag :type="currentTransaction.payment_status === 'paid' ? 'success' : 'warning'">
            {{ currentTransaction.payment_status === 'paid' ? '已付款' : '未付款' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="打印次数">{{ currentTransaction.print_count || 0 }} 次</el-descriptions-item>
        <el-descriptions-item label="交易时间" :span="2">
          {{ formatDateTime(currentTransaction.transaction_time) }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  getWeightRecords, getTransactions, createTransaction, getCategories
} from '@/api'
import dayjs from 'dayjs'

const loading = ref(false)
const submitLoading = ref(false)
const activeTab = ref('pending')
const pendingWeightRecords = ref([])
const transactions = ref([])
const categoryOptions = ref([])
const settleDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const settleFormRef = ref(null)
const settleData = ref(null)
const currentTransaction = ref(null)

const searchForm = reactive({
  transaction_no: '',
  payment_status: '',
  start_date: '',
  end_date: ''
})

const pagination = reactive({
  page: 1,
  per_page: 20,
  total: 0
})

const settleForm = reactive({
  weight_record_id: null,
  category_id: null,
  unit_price: 0,
  other_deduction: 0,
  actual_amount: 0,
  payment_method: 'cash',
  notes: ''
})

const settleRules = {
  category_id: [{ required: true, message: '请选择品类', trigger: 'change' }],
  unit_price: [{ required: true, message: '请输入单价', trigger: 'blur' }],
  actual_amount: [{ required: true, message: '请输入实付金额', trigger: 'blur' }],
  payment_method: [{ required: true, message: '请选择支付方式', trigger: 'change' }]
}

const baseAmount = computed(() => {
  if (!settleData) return 0
  return settleData.actual_weight * settleForm.unit_price
})

const impurityDeduction = computed(() => {
  if (!settleData) return 0
  return settleData.impurity_weight * settleForm.unit_price
})

const totalAmount = computed(() => {
  return baseAmount.value - impurityDeduction.value - settleForm.other_deduction
})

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

const resetSearch = () => {
  searchForm.transaction_no = ''
  searchForm.payment_status = ''
  searchForm.start_date = ''
  searchForm.end_date = ''
  pagination.page = 1
  fetchTransactions()
}

const fetchPendingWeightRecords = async () => {
  loading.value = true
  try {
    const response = await getWeightRecords({ status: 'completed', per_page: 1000 })
    pendingWeightRecords.value = response.data.items
  } catch (error) {
    ElMessage.error('获取待结算记录失败')
  } finally {
    loading.value = false
  }
}

const fetchTransactions = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.per_page,
      ...searchForm
    }
    if (!params.transaction_no) delete params.transaction_no
    if (!params.payment_status) delete params.payment_status
    if (!params.start_date) delete params.start_date
    if (!params.end_date) delete params.end_date
    
    const response = await getTransactions(params)
    transactions.value = response.data.items
    pagination.total = response.data.total
  } catch (error) {
    ElMessage.error('获取交易记录失败')
  } finally {
    loading.value = false
  }
}

const fetchCategories = async () => {
  try {
    const response = await getCategories({ is_active: true, per_page: 1000 })
    categoryOptions.value = response.data.items
  } catch (error) {
    console.error('获取品类列表失败:', error)
  }
}

const handleSettle = (row) => {
  settleData.value = row
  settleForm.weight_record_id = row.id
  settleForm.category_id = row.category_id
  settleForm.unit_price = 0
  settleForm.other_deduction = 0
  settleForm.actual_amount = 0
  settleForm.payment_method = 'cash'
  settleForm.notes = ''
  
  if (row.category_id) {
    const category = categoryOptions.value.find(c => c.id === row.category_id)
    if (category) {
      settleForm.unit_price = category.base_price
    }
  }
  
  settleDialogVisible.value = true
}

const handleCategorySelect = (categoryId) => {
  const category = categoryOptions.value.find(c => c.id === categoryId)
  if (category) {
    settleForm.unit_price = category.base_price
  }
}

const handleSettleSubmit = async () => {
  const valid = await settleFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const data = {
      weight_record_id: settleForm.weight_record_id,
      unit_price: settleForm.unit_price,
      other_deduction: settleForm.other_deduction,
      actual_amount: settleForm.actual_amount,
      payment_method: settleForm.payment_method,
      notes: settleForm.notes
    }
    await createTransaction(data)
    ElMessage.success('结算成功')
    settleDialogVisible.value = false
    fetchPendingWeightRecords()
    fetchTransactions()
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    submitLoading.value = false
  }
}

const handleViewDetail = (row) => {
  currentTransaction.value = row
  detailDialogVisible.value = true
}

const handlePrint = (row) => {
  ElMessage.info('打印功能：请检查后端temp目录下生成的PDF文件')
}

watch(activeTab, (newTab) => {
  if (newTab === 'pending') {
    fetchPendingWeightRecords()
  } else {
    fetchTransactions()
  }
})

onMounted(() => {
  fetchPendingWeightRecords()
  fetchCategories()
})
</script>

<style lang="scss" scoped>
.transaction-container {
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
