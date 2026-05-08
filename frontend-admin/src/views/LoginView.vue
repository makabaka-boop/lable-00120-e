<template>
  <div class="login-container">
    <!-- 左侧装饰区域 -->
    <div class="login-left">
      <div class="brand">
        <div class="brand-icon">
          <el-icon><Management /></el-icon>
        </div>
        <h1>排刀系统</h1>
        <p>智能排产与排刀方案管理平台</p>
      </div>
      <div class="features">
        <div class="feature-item">
          <el-icon><List /></el-icon>
          <span>订单管理</span>
        </div>
        <div class="feature-item">
          <el-icon><Calendar /></el-icon>
          <span>排产计划</span>
        </div>
        <div class="feature-item">
          <el-icon><DataLine /></el-icon>
          <span>排刀优化</span>
        </div>
      </div>
      <div class="decoration">
        <div class="circle circle-1"></div>
        <div class="circle circle-2"></div>
        <div class="circle circle-3"></div>
      </div>
    </div>

    <!-- 右侧登录表单 -->
    <div class="login-right">
      <div class="login-card">
        <div class="card-header">
          <h2>欢迎登录</h2>
          <p>请输入您的账号信息</p>
        </div>
        
        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          class="login-form"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              size="large"
              @keyup.enter="handleLogin"
            >
              <template #prefix>
                <el-icon><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              show-password
              @keyup.enter="handleLogin"
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              @click="handleLogin"
              class="login-btn"
            >
              {{ loading ? '登录中...' : '登 录' }}
            </el-button>
          </el-form-item>
        </el-form>

        <div class="login-tip">
          <el-icon><InfoFilled /></el-icon>
          <span>测试账号: admin / admin123</span>
        </div>
      </div>

      <div class="footer">
        <p>© 2026 造纸公司 · 排刀系统 v1.0.0</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { ElMessage } from 'element-plus'
import { Management, List, Calendar, DataLine, User, Lock, InfoFilled } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const loginFormRef = ref<FormInstance>()

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      const result = await authStore.login(loginForm.username, loginForm.password)
      loading.value = false
      
      if (result.success) {
        ElMessage.success('登录成功')
        router.push('/')
      } else {
        ElMessage.error(result.message || '登录失败')
      }
    }
  })
}
</script>

<style scoped lang="less">
.login-container {
  display: flex;
  min-height: 100vh;
  background: #f5f7fa;
}

.login-left {
  flex: 1;
  background: linear-gradient(135deg, #0052cc 0%, #003d99 100%);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 60px;
  position: relative;
  overflow: hidden;

  .brand {
    text-align: center;
    color: #fff;
    z-index: 1;

    .brand-icon {
      width: 80px;
      height: 80px;
      background: rgba(255, 255, 255, 0.15);
      border-radius: 20px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 24px;
      backdrop-filter: blur(10px);

      .el-icon {
        font-size: 40px;
        color: #fff;
      }
    }

    h1 {
      font-size: 32px;
      font-weight: 600;
      margin: 0 0 12px;
    }

    p {
      font-size: 16px;
      opacity: 0.8;
      margin: 0;
    }
  }

  .features {
    display: flex;
    gap: 40px;
    margin-top: 60px;
    z-index: 1;

    .feature-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
      color: rgba(255, 255, 255, 0.9);

      .el-icon {
        font-size: 28px;
        padding: 16px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 12px;
      }

      span {
        font-size: 14px;
      }
    }
  }

  .decoration {
    position: absolute;
    width: 100%;
    height: 100%;
    top: 0;
    left: 0;
    pointer-events: none;

    .circle {
      position: absolute;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.05);
    }

    .circle-1 {
      width: 400px;
      height: 400px;
      top: -100px;
      right: -100px;
    }

    .circle-2 {
      width: 300px;
      height: 300px;
      bottom: -50px;
      left: -50px;
    }

    .circle-3 {
      width: 200px;
      height: 200px;
      top: 50%;
      left: 20%;
    }
  }
}

.login-right {
  width: 480px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 60px;
  background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);

  .login-card {
    width: 100%;
    max-width: 360px;
    background: #fff;
    padding: 40px;
    border-radius: 16px;
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);

    .card-header {
      margin-bottom: 40px;

      h2 {
        font-size: 28px;
        font-weight: 600;
        color: #1f2937;
        margin: 0 0 8px;
      }

      p {
        font-size: 14px;
        color: #9ca3af;
        margin: 0;
      }
    }

    .login-form {
      :deep(.el-form-item) {
        margin-bottom: 24px;
      }

      :deep(.el-input__wrapper) {
        padding: 4px 16px;
        border-radius: 8px;
        box-shadow: 0 0 0 1px #e5e7eb;
        transition: all 0.2s;

        &:hover {
          box-shadow: 0 0 0 1px #d1d5db;
        }

        &.is-focus {
          box-shadow: 0 0 0 2px rgba(0, 82, 204, 0.2);
        }
      }

      :deep(.el-input__prefix) {
        color: #9ca3af;
      }
    }

    .login-btn {
      width: 100%;
      height: 48px;
      font-size: 16px;
      font-weight: 500;
      border-radius: 8px;
      background: #0052cc;
      border: none;
      transition: all 0.2s;

      &:hover {
        background: #003d99;
        transform: translateY(-1px);
      }

      &:active {
        transform: translateY(0);
      }
    }

    .login-tip {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      margin-top: 24px;
      padding: 12px;
      background: #f0f9ff;
      border-radius: 8px;
      color: #0369a1;
      font-size: 13px;

      .el-icon {
        font-size: 16px;
      }
    }
  }

  .footer {
    margin-top: 60px;

    p {
      font-size: 12px;
      color: #9ca3af;
      margin: 0;
    }
  }
}

// 响应式适配
@media (max-width: 900px) {
  .login-left {
    display: none;
  }

  .login-right {
    width: 100%;
  }
}
</style>
