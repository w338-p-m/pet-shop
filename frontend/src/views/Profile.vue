<script setup>
import { reactive, ref } from 'vue'
import {
  ElButton,
  ElCard,
  ElForm,
  ElFormItem,
  ElInput,
  ElMessage,
} from 'element-plus'
import { onMounted } from 'vue'
import { useUserStore } from '../stores/user'

const store = useUserStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({
  nickname: store.user?.nickname || '',
  phone: store.user?.phone || '',
})

const rules = {
  nickname: [
    { required: true, message: '请输入昵称', trigger: 'blur' },
    { max: 50, message: '昵称不能超过 50 个字符', trigger: 'blur' },
  ],
  phone: [{ max: 20, message: '手机号不能超过 20 个字符', trigger: 'blur' }],
}

onMounted(async () => {
  try {
    const current = await store.refreshMe()
    form.nickname = current.nickname || ''
    form.phone = current.phone || ''
  } catch {
    // request.js already displays the unified error message.
  }
})

async function submit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await store.updateProfile({
      nickname: form.nickname.trim(),
      phone: form.phone.trim() || null,
    })
    ElMessage.success('个人资料已更新')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="profile-page">
    <el-card class="box">
      <h2>个人中心</h2>
      <p class="account">账号：{{ store.user?.username }}</p>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="76px">
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="form.nickname" maxlength="50" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" maxlength="20" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="submit">保存修改</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<style scoped>
.profile-page {
  display: flex;
  justify-content: center;
  padding: 32px 14px;
}
.box {
  width: min(100%, 520px);
}
.box h2 {
  margin: 0 0 8px;
}
.account {
  margin: 0 0 24px;
  color: #888;
}
</style>
