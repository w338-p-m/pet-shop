<script setup>
// 后台登录：复用 B 的 Pinia store（同一套 token），登录后校验角色必须是 admin
import { ElButton, ElCard, ElForm, ElFormItem, ElInput, ElMessage } from 'element-plus'
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../../stores/user'
import { adminLogin } from '../../api/admin'

const router = useRouter()
const route = useRoute()
const store = useUserStore()

const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

async function submit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    const res = await adminLogin({ username: form.username, password: form.password })
    store.setSession(res)

    // 关键：不是管理员就退回，不让他进后台
    if (store.user?.role !== 'admin') {
      store.logout()
      ElMessage.error('这个账号不是管理员，不能进后台')
      return
    }

    ElMessage.success('登录成功')
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : ''
    router.replace(redirect || '/admin/products')
  } catch (err) {
    ElMessage.error(err?.response?.data?.message || err.message || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <el-card class="box">
      <h2 class="title">宠物商店 · 后台</h2>
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @keyup.enter="submit">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="管理员账号" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" show-password placeholder="密码" />
        </el-form-item>
        <el-button type="primary" class="submit" :loading="loading" @click="submit">
          登 录
        </el-button>
      </el-form>
      <p class="tip">只有 admin 角色的账号能进入后台；普通用户请走前台。</p>
    </el-card>
  </div>
</template>

<style scoped>
.login-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: #f0f2f5;
}
.box {
  width: 380px;
}
.title {
  margin: 0 0 18px;
  font-size: 20px;
  text-align: center;
}
.submit {
  width: 100%;
}
.tip {
  margin: 12px 0 0;
  color: #999;
  font-size: 12px;
  text-align: center;
}
</style>
