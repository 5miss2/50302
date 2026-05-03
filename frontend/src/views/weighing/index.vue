<template>
  <div class="weighing-container">
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>过磅记录</span>
              <el-button type="primary" @click="handleAddWeighing">
                <el-icon><Plus /></el-icon> 新建过磅
              </el-button>
            </div>
          </template>
          
          <el-form :inline="true" :model="searchForm" class="search-form">
            <el-form-item label="状态">
              <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 150px">
                <el-option label="待完成" value="pending" />
                <el-option label="已完成" value="completed" />
                <el-option label="已取消" value="cancelled" />
              </el-select>
            </el-form-item>
            <el-form-item label="过磅单号">
              <el-input v-model="searchForm.record_no" placeholder="请输入过磅单号" clearable style="width: 180px" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="fetchWeightRecords">
                <el-icon><Search /></el-icon> 查询
              </el-button>
            </el-form-item>
          </el-form>

          <el-table :data="weightRecords" style="width: 100%" v-loading="loading" stripe>
            <el-table-column prop="record_no" label="过磅单号" width="180" />
            <el-table-column prop="gross_weight" label="毛重(kg)" width="100">
              <template #default="{ row }">
                {{ row.gross_weight?.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="tare_weight" label="皮重(kg)" width="100">
              <template #default="{ row }">
                {{ row.tare_weight?.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="net_weight" label="净重(kg)" width="100">
              <template #default="{ row }">
                {{ row.net_weight?.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="impurity_rate" label="杂质率(%)" width="100">
              <template #default="{ row }">
                {{ row.impurity_rate?.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="actual_weight" label="结算重量(kg)" width="120">
              <template #default="{ row }">
                <span style="font-weight: bold; color: #409EFF">
                  {{ row.actual_weight?.toFixed(2) }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)">
                  {{ getStatusLabel(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <template v-if="row.status === 'pending'">
                  <el-button type="primary" link @click="handleComplete(row)">
                    完成过磅
                  </el-button>
                </template>
                <template v-else>
                  <el-button type="primary" link @click="handleView(row)">
                    查看
                  </el-button>
                </template>
              </template>
            </el-table-column>
          </el-table>

          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.per_page"
            :page-sizes="[10, 20, 50, 100]"
            :total="pagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="fetchWeightRecords"
            @current-change="fetchWeightRecords"
            style="margin-top: 20px; justify-content: flex-end"
          />
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>
            <span>车辆快速查询</span>
          </template>
          <el-form :model="quickSearchForm">
            <el-form-item>
              <el-input
                v-model="quickSearchForm.plate_number"
                placeholder="请输入车牌号"
                @keyup.enter="quickSearchVehicle"
              >
                <template #append>
                  <el-button @click="quickSearchVehicle">
                    <el-icon><Search /></el-icon>
                  </el-button>
                </template>
              </el-input>
            </el-form-item>
          </el-form>
          
          <div v-if="quickSearchResult" class="vehicle-info">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="车牌号">{{ quickSearchResult.plate_number }}</el-descriptions-item>
              <el-descriptions-item label="车辆类型">{{ quickSearchResult.vehicle_type || '-' }}</el-descriptions-item>
              <el-descriptions-item label="司机">{{ quickSearchResult.driver_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="联系电话">{{ quickSearchResult.driver_phone || '-' }}</el-descriptions-item>
              <el-descriptions-item label="皮重">{{ quickSearchResult.tare_weight?.toFixed(2) }} kg</el-descriptions-item>
            </el-descriptions>
            <el-button type="primary" style="width: 100%; margin-top: 15px" @click="handleNewWeighingFromVehicle">
              为此车辆新建过磅
            </el-button>
          </div>
          <el-empty v-else description="请输入车牌号查询" />
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="700px">
      <el-form ref="formRef" :model="weighingForm" :rules="weighingRules" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="车牌号" prop="vehicle_id">
              <el-select
                v-model="weighingForm.vehicle_id"
                placeholder="请选择车辆"
                filterable
                style="width: 100%"
                @change="handleVehicleChange"
              >
                <el-option
                  v-for="vehicle in vehicleOptions"
                  :key="vehicle.id"
                  :label="`${vehicle.plate_number} - ${vehicle.vehicle_type || ''}`"
                  :value="vehicle.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="废品品类" prop="category_id">
              <el-select
                v-model="weighingForm.category_id"
                placeholder="请选择品类"
                style="width: 100%"
                @change="handleCategoryChange"
              >
                <el-option
                  v-for="category in categoryOptions"
                  :key="category.id"
                  :label="category.name"
                  :value="category.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-divider>重量信息</el-divider>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="毛重(kg)" prop="gross_weight">
              <el-input-number v-model="weighingForm.gross_weight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="皮重(kg)" prop="tare_weight">
              <el-input-number v-model="weighingForm.tare_weight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="净重(kg)">
              <el-input :value="calculatedNetWeight?.toFixed(2)" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="杂质率(%)" prop="impurity_rate">
              <el-input-number v-model="weighingForm.impurity_rate" :min="0" :max="100" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="杂质重量(kg)">
              <el-input :value="calculatedImpurityWeight?.toFixed(2)" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结算重量(kg)">
              <el-input :value="calculatedActualWeight?.toFixed(2)" disabled style="font-weight: bold; color: #409EFF" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="备注">
          <el-input v-model="weighingForm.notes" type="textarea" :rows="2" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          {{ isComplete ? '完成过磅' : '创建记录' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  getWeightRecords, createWeightRecord, completeWeightRecord,
  getVehicles, getCategories, getVehicleByPlate
} from '@/api'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isComplete = ref(false)
const formRef = ref(null)
const weightRecords = ref([])
const vehicleOptions = ref([])
const categoryOptions = ref([])
const quickSearchResult = ref(null)

const searchForm = reactive({
  status: '',
  record_no: ''
})

const quickSearchForm = reactive({
  plate_number: ''
})

const pagination = reactive({
  page: 1,
  per_page: 20,
  total: 0
})

const weighingForm = reactive({
  id: null,
  vehicle_id: null,
  category_id: null,
  gross_weight: 0,
  tare_weight: 0,
  impurity_rate: 0,
  notes: ''
})

const weighingRules = {
  vehicle_id: [{ required: true, message: '请选择车辆', trigger: 'change' }],
  gross_weight: [{ required: true, message: '请输入毛重', trigger: 'blur' }],
  tare_weight: [{ required: true, message: '请输入皮重', trigger: 'blur' }]
}

const dialogTitle = computed(() => isComplete.value ? '完成过磅' : '新建过磅')

const calculatedNetWeight = computed(() => {
  return Math.max(0, weighingForm.gross_weight - weighingForm.tare_weight)
})

const calculatedImpurityWeight = computed(() => {
  return calculatedNetWeight.value * (weighingForm.impurity_rate / 100)
})

const calculatedActualWeight = computed(() => {
  return calculatedNetWeight.value - calculatedImpurityWeight.value
})

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    completed: 'success',
    cancelled: 'danger'
  }
  return types[status] || 'info'
}

const getStatusLabel = (status) => {
  const labels = {
    pending: '待完成',
    completed: '已完成',
    cancelled: '已取消'
  }
  return labels[status] || status
}

const fetchWeightRecords = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.per_page,
      ...searchForm
    }
    if (!params.status) delete params.status
    if (!params.record_no) delete params.record_no
    
    const response = await getWeightRecords(params)
    weightRecords.value = response.data.items
    pagination.total = response.data.total
  } catch (error) {
    ElMessage.error('获取过磅记录失败')
  } finally {
    loading.value = false
  }
}

const fetchVehicles = async () => {
  try {
    const response = await getVehicles({ per_page: 1000 })
    vehicleOptions.value = response.data.items
  } catch (error) {
    console.error('获取车辆列表失败:', error)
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

const quickSearchVehicle = async () => {
  if (!quickSearchForm.plate_number) {
    ElMessage.warning('请输入车牌号')
    return
  }
  
  try {
    const response = await getVehicleByPlate(quickSearchForm.plate_number)
    quickSearchResult.value = response.data
  } catch (error) {
    quickSearchResult.value = null
    ElMessage.warning('未找到该车辆')
  }
}

const handleNewWeighingFromVehicle = () => {
  if (quickSearchResult.value) {
    resetWeighingForm()
    weighingForm.vehicle_id = quickSearchResult.value.id
    weighingForm.tare_weight = quickSearchResult.value.tare_weight
    isComplete.value = false
    dialogVisible.value = true
  }
}

const resetWeighingForm = () => {
  weighingForm.id = null
  weighingForm.vehicle_id = null
  weighingForm.category_id = null
  weighingForm.gross_weight = 0
  weighingForm.tare_weight = 0
  weighingForm.impurity_rate = 0
  weighingForm.notes = ''
}

const handleAddWeighing = () => {
  resetWeighingForm()
  isComplete.value = false
  dialogVisible.value = true
}

const handleComplete = (row) => {
  resetWeighingForm()
  weighingForm.id = row.id
  weighingForm.vehicle_id = row.vehicle_id
  weighingForm.category_id = row.category_id
  weighingForm.gross_weight = row.gross_weight
  weighingForm.tare_weight = row.tare_weight
  weighingForm.impurity_rate = row.impurity_rate
  isComplete.value = true
  dialogVisible.value = true
}

const handleView = (row) => {
  ElMessage.info('查看功能开发中')
}

const handleVehicleChange = (vehicleId) => {
  const vehicle = vehicleOptions.value.find(v => v.id === vehicleId)
  if (vehicle && vehicle.tare_weight > 0) {
    weighingForm.tare_weight = vehicle.tare_weight
  }
}

const handleCategoryChange = (categoryId) => {
  const category = categoryOptions.value.find(c => c.id === categoryId)
  if (category && category.impurity_rate >= 0) {
    weighingForm.impurity_rate = category.impurity_rate
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    if (isComplete.value) {
      const data = {
        gross_weight: weighingForm.gross_weight,
        tare_weight: weighingForm.tare_weight,
        impurity_rate: weighingForm.impurity_rate,
        category_id: weighingForm.category_id
      }
      await completeWeightRecord(weighingForm.id, data)
      ElMessage.success('过磅完成')
    } else {
      const data = {
        vehicle_id: weighingForm.vehicle_id,
        category_id: weighingForm.category_id,
        gross_weight: weighingForm.gross_weight,
        tare_weight: weighingForm.tare_weight,
        impurity_rate: weighingForm.impurity_rate,
        notes: weighingForm.notes,
        scale_source: 'manual'
      }
      await createWeightRecord(data)
      ElMessage.success('过磅记录创建成功')
    }
    dialogVisible.value = false
    fetchWeightRecords()
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchWeightRecords()
  fetchVehicles()
  fetchCategories()
})
</script>

<style lang="scss" scoped>
.weighing-container {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .search-form {
    margin-bottom: 20px;
  }
  
  .vehicle-info {
    margin-top: 10px;
  }
}
</style>
