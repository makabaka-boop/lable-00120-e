<template>
  <router-view v-if="$route.path === '/login'" />
  <el-container v-else class="layout-container">
    <el-aside width="240px" class="sidebar">
      <div class="sidebar-header">
        <div class="logo">
          <el-icon class="logo-icon"><Management /></el-icon>
          <span class="logo-text">排刀系统</span>
        </div>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        class="sidebar-menu"
        background-color="#001529"
        text-color="rgba(255, 255, 255, 0.65)"
        active-text-color="#1890ff"
      >
        <el-menu-item index="/">
          <el-icon><HomeFilled /></el-icon>
          <span>工作台</span>
        </el-menu-item>
        <el-menu-item index="/orders">
          <el-icon><List /></el-icon>
          <span>订单管理</span>
        </el-menu-item>
        <el-menu-item index="/plans">
          <el-icon><Calendar /></el-icon>
          <span>排产计划</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container class="main-wrapper">
      <el-header class="layout-header">
        <div class="header-left">
          <Breadcrumb />
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="32" class="user-avatar">
                {{ authStore.user?.username?.charAt(0).toUpperCase() }}
              </el-avatar>
              <span class="username">{{ authStore.user?.username }}</span>
              <el-icon class="dropdown-icon"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item  command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { HomeFilled, List, Management, Calendar, ArrowDown } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'
import Breadcrumb from './components/Breadcrumb.vue'
import { ElMessageBox } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()

const handleCommand = async (command: string) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      await authStore.logout()
      router.push('/login')
    } catch {
      // 用户取消
    }
  } else if (command === 'profile') {
    // 个人中心
    ElMessageBox.alert('个人中心功能开发中', '提示')
  } else if (command === 'settings') {
    // 系统设置
    ElMessageBox.alert('系统设置功能开发中', '提示')
  }
}
</script>

<style lang="less">
html, body, #app {
  height: 100%;
  margin: 0;
  padding: 0;
  overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}
.el-aside{
  overflow: hidden!important;
}
.layout-container {
  height: 100vh;
  display: flex;
  overflow: hidden;
}

.sidebar {
  background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
  border-right: 1px solid #e5e7eb;
  overflow: hidden;
  flex-shrink: 0;
  width: 260px;
  
  .sidebar-header {
    height: 64px;
    line-height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-bottom: 1px solid #e5e7eb;
    background: linear-gradient(135deg, #ffffff 0%, #f9fafb 100%);
    flex-shrink: 0;
    
    .logo {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .logo-icon {
        width: 36px;
        height: 36px;
        background: #0052cc;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-size: 20px;
        box-shadow: 0 4px 12px rgba(0, 82, 204, 0.15);
      }
      
      .logo-text {
        color: #1f2937;
        font-size: 16px;
        font-weight: 700;
        letter-spacing: 0.3px;
      }
    }
  }
  
  .sidebar-menu {
    border-right: none;
    background: transparent;
    height: calc(100vh - 64px);
    overflow-y: auto;
    padding: 16px 8px;
    
    .el-menu-item {
      height: 44px;
      line-height: 44px;
      margin: 6px 0;
      border-radius: 8px;
      padding: 0 16px !important;
      color: #4b5563;
      font-size: 14px;
      font-weight: 500;
      transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
      position: relative;
      
      &:hover {
        background-color: #f3f4f6 !important;
        color: #1f2937;
        transform: translateX(4px);
      }
      
      &.is-active {
        background: #e0f2fe !important;
        color: #0052cc !important;
        box-shadow: 0 2px 8px rgba(0, 82, 204, 0.08);
        
        .el-icon {
          color: #0052cc;
        }
      }
      
      .el-icon {
        font-size: 18px;
        margin-right: 12px;
        color: #9ca3af;
        transition: color 0.25s;
      }
    }
  }
}

// 自定义滚动条
.sidebar-menu::-webkit-scrollbar {
  width: 6px;
}

.sidebar-menu::-webkit-scrollbar-track {
  background: transparent;
}

.sidebar-menu::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
  
  &:hover {
    background: #9ca3af;
  }
}

.main-wrapper {
  display: flex;
  flex-direction: column;
  flex: 1;
  overflow: hidden;
}

.layout-header {
  height: 64px !important;
  line-height: 64px;
  background: #ffffff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px !important;
  flex-shrink: 0;
  z-index: 10;
  border-bottom: 1px solid #e5e7eb;
  
  .header-left {
    flex: 1;
  }
  
  .header-right {
    display: flex;
    align-items: center;
    
    .user-info {
      display: flex;
      align-items: center;
      gap: 12px;
      cursor: pointer;
      padding: 6px 12px;
      border-radius: 6px;
      transition: all 0.3s;
      
      &:hover {
        background-color: #f3f4f6;
      }
      
      .user-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        background: #0052cc;
        color: #fff;
        font-weight: 600;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 14px;
      }
      
      .username {
        font-size: 14px;
        color: #1f2937;
        font-weight: 500;
      }
      
      .dropdown-icon {
        font-size: 12px;
        color: #9ca3af;
        transition: transform 0.3s;
      }
      
      &:hover .dropdown-icon {
        transform: rotate(180deg);
      }
    }
  }
}

.main-content {
  background-color: #f9fafb;
  padding: 24px;
  overflow-y: auto;
  overflow-x: hidden;
  flex: 1;
}

// 滚动条样式
.sidebar-menu::-webkit-scrollbar,
.main-content::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

.sidebar-menu::-webkit-scrollbar-track,
.main-content::-webkit-scrollbar-track {
  background: transparent;
}

.sidebar-menu::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
  
  &:hover {
    background: #9ca3af;
  }
}

.main-content::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
  
  &:hover {
    background: #9ca3af;
  }
}
</style>
