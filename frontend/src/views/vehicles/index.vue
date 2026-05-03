<template>
  <div class="vehicles-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>车辆管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon> 新增车辆
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="车牌号">
          <el-input v-model="searchForm.plate_number" placeholder="请输入车牌号" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchVehicles">
            <el-icon><Search /></el-icon> 查询
          </el-button>
          <el-button @click="resetSearch">
            <el-icon><Refresh /></el-icon> 重置
          </el-button>
        </el-form-item>
      </el-form>

      <el-table :data="vehicles" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="plate_number" label="车牌号" width="150" />
        <el-table-column prop="vehicle_type" label="车辆类型" width="120" />
        <el-table-column prop="driver_name" label="司机姓名" width="120" />
        <el-table-column prop="driver_phone" label="联系电话" width="130" />
        <el-table-column prop="tare_weight" label="皮重(kg)" width="120">
          <template #default="{ row }">
            {{ row.tare_weight?.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="max_weight" label="最大载重(kg)" width="140">
          <template #default="{ row }">
            {{ row.max_weight > 0 ? row.max_weight.toFixed(2) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="last_weigh_in" label="最后过磅时间" width="180">
          <template #default="{ row }">
            {{ row.last_weigh_in ? formatDateTime(row.last_weigh_in) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">
              <el-icon><Edit /></el-icon> 编辑
            </el-button>
            <el-button type="danger" link @click="handleDelete(row)">
              <el-icon><Delete /></el-icon> 删除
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
        @size-change="fetchVehicles"
        @current-change="fetchVehicles"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="车牌号" prop="plate_number">
              <el-input v-model="form.plate_number" placeholder="请输入车牌号" :disabled="isEdit" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="车辆类型" prop="vehicle_type">
              <el-select v-model="form.vehicle_type" placeholder="请选择车辆类型" style="width: 100%" clearable>
                <el-option label="货车" value="货车" />
                <el-option label="三轮车" value="三轮车" />
                <el-option label="电动车" value="电动车" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="司机姓名" prop="driver_name">
              <el-input v-model="form.driver_name" placeholder="请输入司机姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话" prop="driver_phone">
              <el-input v-model="form.driver_phone" placeholder="请输入联系电话" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="皮重(kg)" prop="tare_weight">
              <el-input-number v-model="form.tare_weight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最大载重(kg)" prop="max_weight">
              <el-input-number v-model="form.max_weight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="状态" prop="is_active">
          <el-radio-group v-model="form.is_active">
            <el-radio :value="true">启用</el-radio>
            <el-radio :value="false">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getVehicles, createVehicle, updateVehicle, deleteVehicle } from '@/api'
import dayjs from 'dayjs'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const vehicles = ref([])

const searchForm = reactive({
  plate_number: ''
})

const pagination = reactive({
  page: 1,
  per_page: 20,
  total: 0
})

const form = reactive({
  id: null,
  plate_number: '',
  vehicle_type: '',
  driver_name: '',
  driver_phone: '',
  tare_weight: 0,
  max_weight: 0,
  description: '',
  is_active: true
})

const rules = {
  plate_number: [{ required: true, message: '请输入车牌号', trigger: 'blur' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑车辆' : '新增车辆')

const formatDateTime = (datetime) => {
  if (!datetime) return ''
  return dayjs(datetime).format('YYYY-MM-DD HH:mm:ss')
}

const resetForm = () => {
  form.id = null
  form.plate_number = ''
  form.vehicle_type = ''
  form.driver_name = ''
  form.driver_phone = ''
  form.tare_weight = 0
  form.max_weight = 0
  form.description = ''
  form.is_active = true
}

const resetSearch = () => {
  searchForm.plate_number = ''
  pagination.page = 1
  fetchVehicles()
}

const fetchVehicles = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.per_page,
      ...searchForm
    }
    if (!params.plate_number) delete params.plate_number
    
    const response = await getVehicles(params)
    vehicles.value = response.data.items
    pagination.total = response.data.total
  } catch (error) {
    ElMessage.error('获取车辆列表失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  resetForm()
  isEdit.value = false
  dialogVisible.value = true
}

const handleEdit = (row) => {
  resetForm()
  isEdit.value = true
  Object.assign(form, row)
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定要删除车辆"${row.plate_number}"吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteVehicle(row.id)
      ElMessage.success('删除成功')
      fetchVehicles()
    } catch (error) {
      // 错误已在拦截器中处理
    }
  }).catch(() => {})
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    if (isEdit.value) {
      await updateVehicle(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createVehicle(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchVehicles()
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchVehicles()
})
</script>

<style lang="scss" scoped>
.vehicles-container {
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
