<template>
  <div class="impurity-rules-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>杂质扣重规则</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon> 新增规则
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="适用品类">
          <el-select v-model="searchForm.category_id" placeholder="全部" clearable style="width: 200px" filterable>
            <el-option
              v-for="category in categoryOptions"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchRules">
            <el-icon><Search /></el-icon> 查询
          </el-button>
        </el-form-item>
      </el-form>

      <el-table :data="rules" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="code" label="规则编码" width="150" />
        <el-table-column prop="name" label="规则名称" width="180" />
        <el-table-column label="适用品类" width="120">
          <template #default="{ row }">
            {{ getCategoryName(row.category_id) }}
          </template>
        </el-table-column>
        <el-table-column label="重量范围(kg)" width="180">
          <template #default="{ row }">
            {{ formatWeightRange(row) }}
          </template>
        </el-table-column>
        <el-table-column prop="base_rate" label="基础杂质率(%)" width="130">
          <template #default="{ row }">
            {{ row.base_rate?.toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column prop="extra_rate_per_100kg" label="每百公斤额外(%)" width="150">
          <template #default="{ row }">
            {{ row.extra_rate_per_100kg > 0 ? row.extra_rate_per_100kg.toFixed(2) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="80" />
        <el-table-column prop="is_active" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">
              <el-icon><Edit /></el-icon> 编辑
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
        @size-change="fetchRules"
        @current-change="fetchRules"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="规则编码" prop="code">
              <el-input v-model="form.code" placeholder="请输入规则编码" :disabled="isEdit" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="规则名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入规则名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="适用品类">
              <el-select v-model="form.category_id" placeholder="全部品类" style="width: 100%" clearable filterable>
                <el-option
                  v-for="category in categoryOptions"
                  :key="category.id"
                  :label="category.name"
                  :value="category.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="适用车辆类型">
              <el-select v-model="form.vehicle_type" placeholder="全部车辆" style="width: 100%" clearable>
                <el-option label="货车" value="货车" />
                <el-option label="三轮车" value="三轮车" />
                <el-option label="电动车" value="电动车" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-divider>重量范围</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="最小重量(kg)">
              <el-input-number v-model="form.min_weight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最大重量(kg)">
              <el-input-number v-model="form.max_weight" :min="0" :precision="2" style="width: 100%" :disabled="!form.max_weight">
                <template #suffix>
                  <el-checkbox v-model="unlimitedWeight">不限</el-checkbox>
                </template>
              </el-input-number>
            </el-form-item>
          </el-col>
        </el-row>
        <el-divider>杂质率规则</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="基础杂质率(%)" prop="base_rate">
              <el-input-number v-model="form.base_rate" :min="0" :max="100" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="每百公斤额外(%)">
              <el-input-number v-model="form.extra_rate_per_100kg" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-divider>固定扣减（可选）</el-divider>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="固定扣重(kg)">
              <el-input-number v-model="form.deduction_weight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="固定扣减金额(元)">
              <el-input-number v-model="form.deduction_amount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-input-number v-model="form.priority" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-radio-group v-model="form.is_active">
                <el-radio :value="true">启用</el-radio>
                <el-radio :value="false">禁用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入规则描述" />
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
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getImpurityRules, createImpurityRule, getCategories } from '@/api'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const unlimitedWeight = ref(false)
const formRef = ref(null)
const rules = ref([])
const categoryOptions = ref([])

const searchForm = reactive({
  category_id: null
})

const pagination = reactive({
  page: 1,
  per_page: 20,
  total: 0
})

const form = reactive({
  id: null,
  code: '',
  name: '',
  category_id: null,
  vehicle_type: '',
  min_weight: 0,
  max_weight: null,
  base_rate: 0,
  extra_rate_per_100kg: 0,
  deduction_amount: 0,
  deduction_weight: 0,
  description: '',
  is_active: true,
  priority: 0
})

const formRules = {
  code: [{ required: true, message: '请输入规则编码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入规则名称', trigger: 'blur' }],
  base_rate: [{ required: true, message: '请输入基础杂质率', trigger: 'blur' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑规则' : '新增规则')

watch(unlimitedWeight, (val) => {
  if (val) {
    form.max_weight = null
  } else {
    form.max_weight = 0
  }
})

const getCategoryName = (categoryId) => {
  if (!categoryId) return '全部品类'
  const category = categoryOptions.value.find(c => c.id === categoryId)
  return category ? category.name : '-'
}

const formatWeightRange = (row) => {
  if (row.min_weight === 0 && !row.max_weight) return '全部重量'
  if (!row.max_weight) return `${row.min_weight.toFixed(2)}kg 以上`
  return `${row.min_weight.toFixed(2)}kg - ${row.max_weight.toFixed(2)}kg`
}

const resetForm = () => {
  form.id = null
  form.code = ''
  form.name = ''
  form.category_id = null
  form.vehicle_type = ''
  form.min_weight = 0
  form.max_weight = null
  form.base_rate = 0
  form.extra_rate_per_100kg = 0
  form.deduction_amount = 0
  form.deduction_weight = 0
  form.description = ''
  form.is_active = true
  form.priority = 0
  unlimitedWeight.value = true
}

const fetchRules = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.per_page,
      ...searchForm
    }
    if (!params.category_id) delete params.category_id
    
    const response = await getImpurityRules(params)
    rules.value = response.data.items
    pagination.total = response.data.total
  } catch (error) {
    ElMessage.error('获取规则列表失败')
  } finally {
    loading.value = false
  }
}

const fetchCategories = async () => {
  try {
    const response = await getCategories({ per_page: 1000 })
    categoryOptions.value = response.data.items
  } catch (error) {
    console.error('获取品类列表失败:', error)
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
  unlimitedWeight.value = !row.max_weight
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const data = { ...form }
    if (unlimitedWeight.value) {
      data.max_weight = null
    }
    
    if (!data.category_id) delete data.category_id
    if (!data.vehicle_type) delete data.vehicle_type
    if (!data.max_weight) delete data.max_weight
    
    await createImpurityRule(data)
    ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
    dialogVisible.value = false
    fetchRules()
  } catch (error) {
    // 错误已在拦截器中处理
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchRules()
  fetchCategories()
})
</script>

<style lang="scss" scoped>
.impurity-rules-container {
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
