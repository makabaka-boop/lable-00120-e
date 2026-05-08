<template>
  <div class="order-container">
    <div class="page-header">
      <el-button type="primary" :icon="Plus" @click="dialogVisible = true">新建订单</el-button>
    </div>
    
    <el-card class="table-card" shadow="never">
      <el-table 
        :data="orders" 
        v-loading="loading"
        stripe
        style="width: 100%"
        :header-cell-style="{ background: '#fafafa', color: '#262626', fontWeight: 600 }"
      >
        <template #empty>
          <span>暂无数据</span>
        </template>
        <el-table-column prop="id" label="订单ID" width="100" />
        <el-table-column prop="customer_name" label="客户名称" min-width="150" />
        <el-table-column prop="product_type" label="产品类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getProductTypeTag(row.product_type)">{{ row.product_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量(吨)" width="120" align="right">
          <template #default="{ row }">
            <span class="quantity-text">{{ row.quantity }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="width" label="宽度(mm)" width="120" align="right">
          <template #default="{ row }">
            {{ row.width || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="order_date" label="下单日期" width="180">
          <template #default="{ row }">
            {{ formatDate(row.order_date) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="editOrder(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="deleteOrder(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog 
      v-model="dialogVisible" 
      :title="isEditMode ? '编辑订单' : '新建订单'" 
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form 
        ref="formRef"
        :model="form" 
        :rules="rules"
        label-width="100px"
        label-position="left"
      >
        <el-form-item label="客户名称" prop="customer_name">
          <el-input 
            v-model="form.customer_name" 
            placeholder="请输入客户名称"
            clearable
          />
        </el-form-item>
        <el-form-item label="产品类型" prop="product_type">
          <el-select 
            v-model="form.product_type" 
            placeholder="请选择产品类型"
            style="width: 100%"
          >
            <el-option label="包装纸" value="包装纸" />
            <el-option label="文化纸" value="文化纸" />
            <el-option label="静电复印纸" value="静电复印纸" />
            <el-option label="白卡纸" value="白卡纸" />
          </el-select>
        </el-form-item>
        <el-form-item label="数量(吨)" prop="quantity">
          <el-input-number 
            v-model="form.quantity" 
            :min="0.1"
            :precision="2"
            :step="0.1"
            style="width: 100%"
            placeholder="请输入数量"
          />
        </el-form-item>
        <el-form-item label="需求宽度(mm)" prop="width">
          <el-input-number 
            v-model="form.width" 
            :min="100"
            :max="5000"
            :precision="0"
            style="width: 100%"
            placeholder="请输入宽度"
          />
        </el-form-item>
        <el-form-item label="需求长度(m)" prop="length">
          <el-input-number 
            v-model="form.length" 
            :min="0"
            :precision="2"
            style="width: 100%"
            placeholder="请输入长度（可选）"
          />
        </el-form-item>
        <el-form-item label="每卷数量" prop="quantity_per_roll">
          <el-input-number 
            v-model="form.quantity_per_roll" 
            :min="1"
            :precision="0"
            style="width: 100%"
            placeholder="每卷数量"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false; resetForm()">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitOrder">
          {{ isEditMode ? '更新' : '提交' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import axiosInstance from '../utils/axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const orders = ref<any[]>([])
const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEditMode = ref(false)
const editingOrderId = ref<number | null>(null)
const formRef = ref<FormInstance | null>(null)
const form = ref({
  customer_name: '',
  product_type: '',
  quantity: 0,
  width: 0,
  length: null,
  quantity_per_roll: 1
})

const rules: FormRules = {
  customer_name: [
    { required: true, message: '请输入客户名称', trigger: 'blur' }
  ],
  product_type: [
    { required: true, message: '请选择产品类型', trigger: 'change' }
  ],
  quantity: [
    { required: true, message: '请输入数量', trigger: 'blur' },
    { type: 'number', min: 0.1, message: '数量必须大于0', trigger: 'blur' }
  ],
  width: [
    { required: true, message: '请输入宽度', trigger: 'blur' },
    { type: 'number', min: 100, max: 5000, message: '宽度应在100-5000mm之间', trigger: 'blur' }
  ]
}

const getProductTypeTag = (type: string) => {
  const map: Record<string, string> = {
    '包装纸': '',
    '文化纸': 'success',
    '静电复印纸': 'warning',
    '白卡纸': 'info'
  }
  return map[type] || ''
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    'pending': 'warning',
    'planned': 'info',
    'completed': 'success'
  }
  return map[status] || ''
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    'pending': '待处理',
    'planned': '已规划',
    'completed': '已完成'
  }
  return map[status] || status
}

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

const fetchOrders = async () => {
  loading.value = true
  try {
    const response = await axiosInstance.get('/orders')
    orders.value = response.data
  } catch (error) {
    console.error('Failed to fetch orders', error)
    ElMessage.error('获取订单列表失败')
  } finally {
    loading.value = false
  }
}

const editOrder = (row: any) => {
  isEditMode.value = true
  editingOrderId.value = row.id
  form.value = {
    customer_name: row.customer_name,
    product_type: row.product_type,
    quantity: row.quantity,
    width: row.width || 0,
    length: row.length,
    quantity_per_roll: row.quantity_per_roll || 1
  }
  dialogVisible.value = true
}

const submitOrder = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        if (isEditMode.value && editingOrderId.value) {
          await axiosInstance.put(`/orders/${editingOrderId.value}`, form.value)
          ElMessage.success('订单更新成功')
        } else {
          await axiosInstance.post('/orders', form.value)
          ElMessage.success('订单创建成功')
        }
        dialogVisible.value = false
        resetForm()
        fetchOrders()
      } catch (error) {
        const err = error as any
        console.error('Failed to save order', err)
        ElMessage.error(err.response?.data?.error || (isEditMode.value ? '更新订单失败' : '创建订单失败'))
      } finally {
        submitting.value = false
      }
    }
  })
}

const resetForm = () => {
  isEditMode.value = false
  editingOrderId.value = null
  if (formRef.value) {
    formRef.value.resetFields()
  }
  form.value = {
    customer_name: '',
    product_type: '',
    quantity: 0,
    width: 0,
    length: null,
    quantity_per_roll: 1
  }
}

// const viewOrder = (row: any) => {
//   ElMessageBox.alert(
//     `订单ID: ${row.id}\n客户名称: ${row.customer_name}\n产品类型: ${row.product_type}\n数量: ${row.quantity}吨\n状态: ${getStatusText(row.status)}`,
//     '订单详情',
//     { confirmButtonText: '确定' }
//   )
// }

const deleteOrder = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axiosInstance.delete(`/orders/${row.id}`)
    ElMessage.success('删除成功')
    fetchOrders()
  } catch (error) {
    const err = error as any
    ElMessage.error(err.response?.data?.error || '删除失败')
  }
}

onMounted(fetchOrders)
</script>

<style scoped lang="less">
.order-container {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
    
    
  }
  
  .table-card {
    border-radius: 8px;
    border: 1px solid #e8e8e8;
    
    .quantity-text {
      font-weight: 600;
      color: #1890ff;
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
</style>
