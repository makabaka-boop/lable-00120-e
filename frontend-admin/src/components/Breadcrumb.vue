<template>
  <el-breadcrumb separator="/" class="breadcrumb-container">
    <el-breadcrumb-item
      v-for="(item, index) in breadcrumbList"
      :key="index"
      :to="index < breadcrumbList.length - 1 ? item.path : undefined"
    >
      <el-icon v-if="index === 0" class="breadcrumb-icon"><HomeFilled /></el-icon>
      {{ item.title }}
    </el-breadcrumb-item>
  </el-breadcrumb>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { HomeFilled } from '@element-plus/icons-vue'

const route = useRoute()

const breadcrumbList = computed(() => {
  return (route.meta.breadcrumb as Array<{ title: string; path: string }>) || []
})
</script>

<style scoped lang="less">
.breadcrumb-container {
  :deep(.el-breadcrumb__item) {
    .el-breadcrumb__inner {
      color: #666;
      font-weight: 400;
      font-size: 14px;
      
      &.is-link {
        color: #1890ff;
        cursor: pointer;
        transition: color 0.3s;
        
        &:hover {
          color: #40a9ff;
        }
      }
    }
    
    &:last-child {
      .el-breadcrumb__inner {
        color: #333;
        font-weight: 500;
      }
    }
  }
  
  .breadcrumb-icon {
    margin-right: 4px;
    font-size: 14px;
  }
}
</style>
