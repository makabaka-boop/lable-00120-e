<template>
  <div class="home-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :xs="12" :sm="6">
        <div class="stat-card" @click="$router.push('/orders')">
          <div class="stat-header">
            <span class="stat-label">待处理订单</span>
            <el-icon class="stat-icon pending"><Clock /></el-icon>
          </div>
          <div class="stat-value">{{ orderStats.pending }}</div>
          <div class="stat-footer">
            <span>共 {{ orderStats.total }} 个订单</span>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card" @click="$router.push('/orders')">
          <div class="stat-header">
            <span class="stat-label">已完成订单</span>
            <el-icon class="stat-icon success"><CircleCheck /></el-icon>
          </div>
          <div class="stat-value">{{ orderStats.completed }}</div>
          <div class="stat-footer">
            <span>完成率 {{ completionRate }}%</span>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card" @click="$router.push('/plans')">
          <div class="stat-header">
            <span class="stat-label">排产计划</span>
            <el-icon class="stat-icon primary"><Calendar /></el-icon>
          </div>
          <div class="stat-value">{{ planStats.total }}</div>
          <div class="stat-footer">
            <span>{{ planStats.draft }} 个草稿</span>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card">
          <div class="stat-header">
            <span class="stat-label">可用纸机</span>
            <el-icon class="stat-icon warning"><Setting /></el-icon>
          </div>
          <div class="stat-value">{{ machineStats.active }}</div>
          <div class="stat-footer">
            <span>总产能 {{ machineStats.totalCapacity }} 吨/天</span>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 内容区域 -->
    <el-row :gutter="20">
      <!-- 待处理订单列表 -->
      <el-col :xs="24" :lg="14">
        <el-card class="content-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>待处理订单</span>
              <el-button type="primary" link @click="$router.push('/orders')">查看全部</el-button>
            </div>
          </template>
          <el-table :data="recentOrders" size="small" style="width: 100%">
            <template #empty><span>暂无数据</span></template>
            <el-table-column prop="customer_name" label="客户" min-width="120" />
            <el-table-column prop="product_type" label="产品" width="100">
              <template #default="{ row }">
                <el-tag size="small" type="info">{{ row.product_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="quantity" label="数量(吨)" width="90" align="right" />
            <el-table-column prop="width" label="宽度(mm)" width="90" align="right" />
            <el-table-column prop="order_date" label="下单时间" width="100">
              <template #default="{ row }">
                {{ formatDate(row.order_date) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 右侧信息 -->
      <el-col :xs="24" :lg="10">
        <!-- 产品类型分布 -->
        <el-card class="content-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>订单产品分布</span>
            </div>
          </template>
          <div class="distribution-list">
            <div v-for="item in productDistribution" :key="item.name" class="distribution-item">
              <div class="distribution-info">
                <span class="distribution-name">{{ item.name }}</span>
                <span class="distribution-value">{{ item.count }} 单 / {{ item.quantity }} 吨</span>
              </div>
              <el-progress 
                :percentage="item.percent" 
                :stroke-width="8"
                :show-text="false"
                :color="item.color"
              />
            </div>
          </div>
        </el-card>

        <!-- 纸机状态 -->
        <el-card class="content-card" shadow="never" style="margin-top: 20px;">
          <template #header>
            <div class="card-header">
              <span>纸机配置</span>
            </div>
          </template>
          <div class="machine-list">
            <div v-for="machine in machines" :key="machine.machine_id" class="machine-item">
              <div class="machine-info">
                <span class="machine-name">{{ machine.machine_name }}</span>
                <el-tag size="small" :type="machine.is_active ? 'success' : 'info'">
                  {{ machine.is_active ? '运行中' : '停机' }}
                </el-tag>
              </div>
              <div class="machine-specs">
                <span>最大宽度: {{ machine.max_width }}mm</span>
                <span>日产能: {{ machine.daily_capacity }}吨</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Clock, CircleCheck, Calendar, Setting } from '@element-plus/icons-vue'
import axiosInstance from '../utils/axios'

const orderStats = ref({ total: 0, pending: 0, completed: 0 })
const planStats = ref({ total: 0, draft: 0 })
const machineStats = ref({ active: 0, totalCapacity: 0 })
const recentOrders = ref<any[]>([])
const machines = ref<any[]>([])
const productDistribution = ref<any[]>([])

const completionRate = computed(() => {
  if (orderStats.value.total === 0) return 0
  return Math.round((orderStats.value.completed / orderStats.value.total) * 100)
})

const formatDate = (dateStr: string) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const colors = ['#0052cc', '#00b96b', '#faad14', '#ff4d4f']

const fetchData = async () => {
  try {
    const [ordersRes, plansRes, machinesRes] = await Promise.all([
      axiosInstance.get('/orders'),
      axiosInstance.get('/plans'),
      axiosInstance.get('/machines')
    ])
    
    const orders = ordersRes.data || []
    const plans = plansRes.data || []
    const machineList = machinesRes.data || []
    
    // 订单统计
    orderStats.value = {
      total: orders.length,
      pending: orders.filter((o: any) => o.status === 'pending').length,
      completed: orders.filter((o: any) => o.status === 'completed').length
    }
    
    // 计划统计
    planStats.value = {
      total: plans.length,
      draft: plans.filter((p: any) => p.status === 'draft').length
    }
    
    // 纸机统计
    machines.value = machineList
    const activeMachines = machineList.filter((m: any) => m.is_active)
    machineStats.value = {
      active: activeMachines.length,
      totalCapacity: activeMachines.reduce((sum: number, m: any) => sum + m.daily_capacity, 0)
    }
    
    // 待处理订单（最近5条）- 按创建时间倒序
    recentOrders.value = orders
      .filter((o: any) => o.status === 'pending')
      .sort((a: any, b: any) => new Date(b.order_date).getTime() - new Date(a.order_date).getTime())
      .slice(0, 5)
    
    // 产品类型分布
    const typeMap: Record<string, { count: number; quantity: number }> = {}
    orders.forEach((o: any) => {
      if (!typeMap[o.product_type]) {
        typeMap[o.product_type] = { count: 0, quantity: 0 }
      }
      const typeData = typeMap[o.product_type]
      if (typeData) {
        typeData.count++
        typeData.quantity += o.quantity || 0
      }
    })
    
    const totalQuantity = Object.values(typeMap).reduce((sum, t) => sum + t.quantity, 0)
    productDistribution.value = Object.entries(typeMap).map(([name, data], index) => ({
      name,
      count: data.count,
      quantity: Math.round(data.quantity * 10) / 10,
      percent: totalQuantity > 0 ? Math.round((data.quantity / totalQuantity) * 100) : 0,
      color: colors[index % colors.length]
    }))
  } catch (error) {
    console.error('Failed to fetch data', error)
  }
}

onMounted(fetchData)
</script>

<style scoped lang="less">
.home-container {
  .stats-row {
    margin-bottom: 20px;
  }

  .stat-card {
    background: #fff;
    border-radius: 8px;
    padding: 20px;
    border: 1px solid #ebeef5;
    cursor: pointer;
    transition: all 0.2s;

    &:hover {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    }

    .stat-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;

      .stat-label {
        font-size: 14px;
        color: #909399;
      }

      .stat-icon {
        font-size: 20px;
        &.pending { color: #e6a23c; }
        &.success { color: #67c23a; }
        &.primary { color: #0052cc; }
        &.warning { color: #909399; }
      }
    }

    .stat-value {
      font-size: 28px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 8px;
    }

    .stat-footer {
      font-size: 12px;
      color: #909399;
    }
  }

  .content-card {
    border-radius: 8px;

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-weight: 500;
    }
  }

  .distribution-list {
    .distribution-item {
      margin-bottom: 16px;

      &:last-child {
        margin-bottom: 0;
      }

      .distribution-info {
        display: flex;
        justify-content: space-between;
        margin-bottom: 8px;

        .distribution-name {
          font-size: 14px;
          color: #606266;
        }

        .distribution-value {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }

  .machine-list {
    .machine-item {
      padding: 12px 0;
      border-bottom: 1px solid #f0f0f0;

      &:last-child {
        border-bottom: none;
        padding-bottom: 0;
      }

      &:first-child {
        padding-top: 0;
      }

      .machine-info {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;

        .machine-name {
          font-size: 14px;
          font-weight: 500;
          color: #303133;
        }
      }

      .machine-specs {
        display: flex;
        gap: 16px;
        font-size: 12px;
        color: #909399;
      }
    }
  }
}
</style>
