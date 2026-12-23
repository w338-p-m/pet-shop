<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import { register as apiRegister } from '../api/auth'
import { toastError } from '../utils/error'

const router = useRouter()
const route = useRoute()
const store = useUserStore()

const mode = ref('login')
const formRef = ref()
const loading = ref(false)

const form = reactive({ username: '', password: '', nickname: '' })

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名 3–20 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少 6 位', trigger: 'blur' },
  ],
}

function toggleMode() {
  mode.value = mode.value === 'login' ? 'register' : 'login'
  formRef.value?.clearValidate()
}

async function submit() {
  if (loading.value) return
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    if (mode.value === 'register') {
      const res = await apiRegister(form)
      store.setSession(res)
      ElMessage.success('注册成功，已自动登录')
    } else {
      await store.login({ username: form.username, password: form.password })
      ElMessage.success('登录成功')
    }
    router.replace(route.query.redirect || '/')
  } catch (e) {
    toastError(e, '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <el-card class="box">
      <h2 class="title">{{ mode === 'login' ? '登录' : '注册' }}</h2>

      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @keyup.enter="submit">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="如 user1 或 admin" />
        </el-form-item>

        <el-form-item v-if="mode === 'register'" label="昵称" prop="nickname">
          <el-input v-model="form.nickname" placeholder="不填就用用户名" />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" show-password placeholder="123456" />
        </el-form-item>

        <el-button type="primary" class="submit" :loading="loading" @click="submit">
          {{ mode === 'login' ? '登录' : '注册并登录' }}
        </el-button>
      </el-form>

      <div class="foot">
        <span>{{ mode === 'login' ? '还没有账号？' : '已经有账号？' }}</span>
        <el-link type="primary" :underline="false" @click="toggleMode">
          {{ mode === 'login' ? '去注册' : '去登录' }}
        </el-link>
      </div>

      <p class="tip">测试账号：admin / secret123　user1 / pass123　demo / 123456</p>
    </el-card>
  </div>
</template>

<style scoped>
.login-page { display: flex; justify-content: center; padding-top: 40px; }
.box { width: 380px; }
.title { margin: 0 0 18px; font-size: 20px; text-align: center; }
.submit { width: 100%; }
.foot { margin-top: 14px; font-size: 13px; text-align: center; }
.tip { margin: 14px 0 0; color: #999; font-size: 12px; text-align: center; }
</style>