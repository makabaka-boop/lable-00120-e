<template>
  <div class="plan-container">
    <div class="page-header">
      <el-button type="primary" :icon="Plus" @click="openCreateDialog">生成新计划</el-button>
    </div>
    
    <el-card class="table-card" shadow="never">
      <el-table 
        :data="plans" 
        v-loading="loading"
        stripe
        style="width: 100%"
        :header-cell-style="{ background: '#fafafa', color: '#262626', fontWeight: 600 }"
      >
        <template #empty>
          <span>暂无数据</span>
        </template>
        <el-table-column prop="id" label="计划ID" width="100" />
        <el-table-column prop="machine_id" label="机台号" width="150">
          <template #default="{ row }">
            <el-tag type="info">{{ row.machine_id }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_output" label="总产量(吨)" width="150" align="right">
          <template #default="{ row }">
            <span class="output-text">{{ row.total_output }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="plan_date" label="计划日期" min-width="200">
          <template #default="{ row }">
            {{ formatDate(row.plan_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="关联订单" min-width="150">
          <template #default="{ row }">
            <span>{{ row.orders?.length || 0 }} 个订单</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="360" fixed="right">
          <template #default="{ row }">
            <el-button type="warning" link size="small" @click="editPlan(row)">编辑</el-button>
            <el-button type="primary" link size="small" @click="viewScheme(row)">查看排刀方案</el-button>
            <el-button type="success" link size="small" @click="generateScheme(row)">生成排刀方案</el-button>
            <el-button type="danger" link size="small" @click="deletePlan(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 创建/编辑计划对话框 -->
    <el-dialog 
      v-model="showCreateDialog" 
      :title="isEditMode ? '编辑排产计划' : '生成排产计划'" 
      width="600px"
    >
      <el-form label-width="120px">
        <el-form-item label="选择订单">
          <el-select 
            v-model="selectedOrderIds" 
            multiple 
            :placeholder="isEditMode ? '选择要关联的订单' : '选择要排产的订单'"
            style="width: 100%"
            filterable
          >
            <el-option
              v-for="order in availableOrders"
              :key="order.id"
              :label="`${order.customer_name} - ${order.product_type} - ${order.quantity}吨`"
              :value="order.id"
            />
          </el-select>
          <div style="margin-top: 8px; color: #999; font-size: 12px;">
            <span v-if="isEditMode">提示：编辑时会更新关联的订单</span>
            <span v-else>提示：选择订单后系统会自动生成计划</span>
          </div>
        </el-form-item>
        <el-form-item label="或手动创建">
          <el-checkbox v-model="manualCreate" :disabled="isEditMode">手动创建计划</el-checkbox>
        </el-form-item>
        <template v-if="manualCreate || isEditMode">
          <el-form-item label="机台号">
            <el-select v-model="manualPlan.machine_id" placeholder="选择机台" style="width: 100%">
              <el-option
                v-for="machine in machines"
                :key="machine.machine_id"
                :label="`${machine.machine_name} (${machine.machine_id})`"
                :value="machine.machine_id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="总产量(吨)">
            <el-input-number v-model="manualPlan.total_output" :min="0.1" :precision="2" style="width: 100%" />
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="manualPlan.status" placeholder="选择状态" style="width: 100%">
              <el-option label="草稿" value="draft" />
              <el-option label="已确认" value="confirmed" />
              <el-option label="已完成" value="completed" />
            </el-select>
          </el-form-item>
        </template>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false; resetPlanForm()">取消</el-button>
        <el-button type="primary" :loading="creating" @click="savePlan">
          {{ isEditMode ? '更新' : '确定' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 生成排刀方案对话框 -->
    <el-dialog 
      v-model="showSchemeDialog" 
      title="生成排刀方案" 
      width="500px"
    >
      <el-form label-width="120px">
        <el-form-item label="母卷宽度(mm)">
          <el-input-number 
            v-model="parentWidth" 
            :min="1000" 
            :max="5000" 
            :precision="0"
            style="width: 100%"
            placeholder="请输入母卷宽度"
          />
          <div style="margin-top: 8px; color: #999; font-size: 12px;">
            提示：如果不填写，将使用纸机的最大宽度
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSchemeDialog = false">取消</el-button>
        <el-button type="primary" :loading="generatingScheme" @click="doGenerateScheme">生成</el-button>
      </template>
    </el-dialog>

    <!-- 排刀方案详情对话框 -->
    <el-dialog 
      v-model="showSchemeDetailDialog" 
      title="排刀方案详情" 
      width="900px"
    >
      <div v-if="currentScheme">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="母卷宽度">{{ currentScheme.parent_width }} mm</el-descriptions-item>
          <el-descriptions-item label="利用率">{{ currentScheme.efficiency }}%</el-descriptions-item>
          <el-descriptions-item label="废料宽度">{{ currentScheme.trim_loss }} mm</el-descriptions-item>
          <el-descriptions-item label="总卷数">{{ getTotalRolls() }} 卷</el-descriptions-item>
        </el-descriptions>
        
        <el-divider>排刀明细</el-divider>
        
        <!-- 按卷分组显示 -->
        <div v-for="(scheme, schemeIndex) in getSchemeList()" :key="schemeIndex" style="margin-bottom: 24px;">
          <div style="margin-bottom: 12px; font-weight: 600; color: #333;">
            第 {{ Number(schemeIndex) + 1 }} 卷
            <span style="margin-left: 16px; font-size: 12px; font-weight: normal; color: #999;">
              使用宽度: {{ scheme.total_width }}mm | 废料: {{ scheme.trim_loss }}mm | 利用率: {{ scheme.efficiency }}%
            </span>
          </div>
          <el-table :data="scheme.items" stripe border size="small" style="width: 100%">
            <el-table-column type="index" label="序号" width="80" align="center" />
            <el-table-column prop="width" label="宽度(mm)" min-width="150" align="right">
              <template #default="{ row }">
                <span style="font-weight: 500;">{{ row.width }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="count" label="数量" width="120" align="center">
              <template #default="{ row }">
                <el-tag type="info" size="small">{{ row.count }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="客户名称" min-width="150" align="center">
              <template #default="{ row }">
                <span v-if="row.customer_name && row.customer_name !== '-'">{{ row.customer_name }}</span>
                <span v-else style="color: #999;">-</span>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <!-- 如果没有数据，显示提示 -->
        <el-empty v-if="!getSchemeList() || getSchemeList().length === 0" description="暂无排刀明细数据" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import axiosInstance from '../utils/axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const plans = ref<any[]>([])
const pendingOrders = ref<any[]>([])
const allOrders = ref<any[]>([])
const machines = ref<any[]>([])
const loading = ref(false)
const creating = ref(false)
const generatingScheme = ref(false)
const showCreateDialog = ref(false)
const showSchemeDialog = ref(false)
const showSchemeDetailDialog = ref(false)
const isEditMode = ref(false)
const editingPlanId = ref<number | null>(null)
const selectedOrderIds = ref([])
const manualCreate = ref(false)
const parentWidth = ref<number | null>(null)
const currentPlanId = ref<number | null>(null)
const currentScheme = ref<any>(null)

const manualPlan = ref({
  machine_id: '',
  total_output: 0,
  status: 'draft'
})

const availableOrders = computed<any[]>(() => {
  if (isEditMode.value) {
    // 编辑模式下，显示所有订单（包括已关联的）
    return allOrders.value
  } else {
    // 新建模式下，只显示待处理的订单
    return pendingOrders.value
  }
})

const formatDate = (dateStr: string) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    'draft': 'info',
    'confirmed': 'success',
    'completed': ''
  }
  return map[status] || ''
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    'draft': '草稿',
    'confirmed': '已确认',
    'completed': '已完成'
  }
  return map[status] || status
}

const fetchPlans = async () => {
  loading.value = true
  try {
    const response = await axiosInstance.get('/plans')
    plans.value = response.data
  } catch (error) {
    console.error('Failed to fetch plans', error)
    ElMessage.error('获取计划列表失败')
  } finally {
    loading.value = false
  }
}

const fetchPendingOrders = async () => {
  try {
    const response = await axiosInstance.get('/orders')
    allOrders.value = response.data || []
    pendingOrders.value = allOrders.value.filter((o: any) => o.status === 'pending')
  } catch (error) {
    console.error('Failed to fetch orders', error)
  }
}

const fetchMachines = async () => {
  try {
    const response = await axiosInstance.get('/machines')
    machines.value = response.data || []
  } catch (error) {
    console.error('Failed to fetch machines', error)
  }
}

const editPlan = (row: any) => {
  isEditMode.value = true
  editingPlanId.value = row.id
  manualCreate.value = true
  
  // 填充表单数据
  manualPlan.value = {
    machine_id: row.machine_id,
    total_output: row.total_output,
    status: row.status || 'draft'
  }
  
  // 填充关联的订单ID
  selectedOrderIds.value = (row.orders || []).map((o: any) => o.id)
  
  showCreateDialog.value = true
}

const savePlan = async () => {
  creating.value = true
  try {
    if (isEditMode.value && editingPlanId.value) {
      // 更新计划
      const updateData: any = {
        machine_id: manualPlan.value.machine_id,
        total_output: manualPlan.value.total_output,
        status: manualPlan.value.status
      }
      
      // 如果选择了订单，更新关联
      if (selectedOrderIds.value.length > 0) {
        updateData.order_ids = selectedOrderIds.value
      }
      
      await axiosInstance.put(`/plans/${editingPlanId.value}`, updateData)
      ElMessage.success('计划更新成功')
    } else {
      // 创建新计划
      if (manualCreate.value) {
        await axiosInstance.post('/plans', {
          machine_id: manualPlan.value.machine_id,
          total_output: manualPlan.value.total_output
        })
      } else {
        if (selectedOrderIds.value.length === 0) {
          ElMessage.warning('请选择至少一个订单')
          return
        }
        await axiosInstance.post('/plans', {
          order_ids: selectedOrderIds.value
        })
      }
      ElMessage.success('计划生成成功')
    }
    
    showCreateDialog.value = false
    resetPlanForm()
    fetchPlans()
    fetchPendingOrders()
  } catch (error) {
    const err = error as any
    console.error('Failed to save plan', err)
    ElMessage.error(err.response?.data?.error || (isEditMode.value ? '计划更新失败' : '计划生成失败'))
  } finally {
    creating.value = false
  }
}

const resetPlanForm = () => {
  isEditMode.value = false
  editingPlanId.value = null
  selectedOrderIds.value = []
  manualCreate.value = false
  manualPlan.value = {
    machine_id: '',
    total_output: 0,
    status: 'draft'
  }
}

const openCreateDialog = () => {
  resetPlanForm()
  showCreateDialog.value = true
}

const generateScheme = (row: any) => {
  currentPlanId.value = row.id
  parentWidth.value = null
  showSchemeDialog.value = true
}

const doGenerateScheme = async () => {
  if (!currentPlanId.value) return
  
  generatingScheme.value = true
  try {
    const data: any = {}
    if (parentWidth.value) {
      data.parent_width = parentWidth.value
    }
    
    const response = await axiosInstance.post(`/plans/${currentPlanId.value}/slitting-scheme`, data)
    ElMessage.success('排刀方案生成成功')
    showSchemeDialog.value = false
    currentScheme.value = response.data
    showSchemeDetailDialog.value = true
  } catch (error) {
    const err = error as any
    console.error('Failed to generate scheme', err)
    ElMessage.error(err.response?.data?.error || '排刀方案生成失败')
  } finally {
    generatingScheme.value = false
  }
}

const getSchemeList = () => {
  if (!currentScheme.value || !currentScheme.value.scheme_details) {
    return []
  }
  // scheme_details 是一个数组，每个元素是一个方案对象，包含 items 数组
  return currentScheme.value.scheme_details
}

const getTotalRolls = () => {
  const schemes = getSchemeList()
  return schemes.length
}

const viewScheme = async (row: any) => {
  try {
    const response = await axiosInstance.get(`/plans/${row.id}/slitting-scheme`)
    currentScheme.value = response.data
    showSchemeDetailDialog.value = true
  } catch (error) {
    const err = error as any
    if (err.response?.status === 404) {
      ElMessage.warning('该计划尚未生成排刀方案')
    } else {
      ElMessage.error('获取排刀方案失败')
    }
  }
}

const deletePlan = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该计划吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axiosInstance.delete(`/plans/${row.id}`)
    ElMessage.success('删除成功')
    fetchPlans()
    fetchPendingOrders()
  } catch (error) {
    const err = error as any
    if (err.response?.status !== undefined && err.response?.status !== 400) {
      ElMessage.error(err.response?.data?.error || '删除失败')
    }
  }
}

onMounted(() => {
  fetchPlans()
  fetchPendingOrders()
  fetchMachines()
})
</script>

<style scoped lang="less">
.plan-container {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
    
  }
  
  .table-card {
    border-radius: 8px;
    border: 1px solid #e8e8e8;
    
    .output-text {
      font-weight: 600;
      color: #52c41a;
    }
  }
}

:deep(.el-dialog__header) {
  text-align: left;
  padding: 20px 32px;
  border-bottom: 1px solid #f0f0f0;
}

:deep(.el-dialog__body) {
  padding: 24px 32px;
}

:deep(.el-dialog__footer) {
  padding: 16px 32px;
  border-top: 1px solid #f0f0f0;
}

:deep(.el-table) {
  width: 100% !important;
}

:deep(.el-table__body-wrapper) {
  width: 100% !important;
}

:deep(.el-table__header-wrapper) {
  width: 100% !important;
}
</style>
