<script setup>
// 商品新增 / 编辑弹窗（新增与编辑共用）
// 用法：<ProductDialog v-model="dialogVisible" :product="editing" :categories="categories" @saved="load" />
// product 为 null → 新增；传一行 → 编辑
import {
  ElButton,
  ElDialog,
  ElForm,
  ElFormItem,
  ElInput,
  ElInputNumber,
  ElMessage,
  ElOption,
  ElSelect,
  ElSwitch,
} from 'element-plus'
import { computed, reactive, ref, watch } from 'vue'
import { createProduct, updateProduct, uploadImage } from '../../api/admin'
import { resolveAssetUrl } from '../../api/asset'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  product: { type: Object, default: null },
  categories: { type: Array, default: () => [] },
})
const emit = defineEmits(['update:modelValue', 'saved'])

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

const isEdit = computed(() => !!props.product)
const title = computed(() => (isEdit.value ? '编辑商品' : '新增商品'))
const saving = ref(false)
const formRef = ref()
const fileInput = ref()
const uploading = ref(false)

const EMPTY = {
  name: '',
  subtitle: '',
  categoryId: null,
  price: 0,
  stock: 0,
  status: 1,
  description: '',
  mainImage: '',
}
const form = reactive({ ...EMPTY })
const previewUrl = computed(() => (form.mainImage ? resolveAssetUrl(form.mainImage) : ''))

function pickImage() {
  fileInput.value?.click()
}

async function onFileChange(e) {
  const file = e.target.files && e.target.files[0]
  if (!file) return
  if (file.size > 2 * 1024 * 1024) {
    ElMessage.error('图片不能超过 2 MB')
    e.target.value = ''
    return
  }
  uploading.value = true
  try {
    form.mainImage = await uploadImage(file)
    ElMessage.success('上传成功')
  } catch (err) {
    ElMessage.error('上传失败：' + (err?.response?.data?.message || err.message))
  } finally {
    uploading.value = false
    e.target.value = ''
  }
}

const rules = {
  name: [{ required: true, message: '请输入商品名称', trigger: 'blur' }],
  categoryId: [{ required: true, message: '请选择分类', trigger: 'change' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存', trigger: 'blur' }],
}

// 每次打开时回填（编辑）或重置（新增）
watch(
  () => props.modelValue,
  (open) => {
    if (!open) return
    const p = props.product
    if (p) {
      Object.assign(form, {
        name: p.name || '',
        subtitle: p.subtitle || '',
        categoryId: p.categoryId ?? p.category_id ?? null,
        price: Number(p.price) || 0,
        stock: Number(p.stock) || 0,
        status: p.status === 0 ? 0 : 1,
        description: p.description ?? p.desc ?? '',
        mainImage: p.mainImage || p.main_image || p.image || '',
      })
    } else {
      Object.assign(form, EMPTY)
    }
    formRef.value?.clearValidate()
  },
)

async function submit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    const payload = { ...form }
    if (isEdit.value) {
      await updateProduct(props.product.id, payload)
      ElMessage.success('已保存')
    } else {
      await createProduct(payload)
      ElMessage.success('已新增')
    }
    visible.value = false
    emit('saved')
  } catch (err) {
    ElMessage.error('保存失败：' + (err?.response?.data?.message || err.message))
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <el-dialog v-model="visible" :title="title" width="560px" destroy-on-close>
    <el-form ref="formRef" :model="form" :rules="rules" label-width="92px">
      <el-form-item label="名称" prop="name">
        <el-input v-model="form.name" maxlength="100" placeholder="商品名称" />
      </el-form-item>
      <el-form-item label="副标题" prop="subtitle">
        <el-input v-model="form.subtitle" maxlength="200" placeholder="选填，一句话卖点" />
      </el-form-item>
      <el-form-item label="分类" prop="categoryId">
        <el-select v-model="form.categoryId" placeholder="请选择分类" style="width: 100%">
          <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="价格（元）" prop="price">
        <el-input-number v-model="form.price" :min="0" :precision="2" :step="1" />
      </el-form-item>
      <el-form-item label="库存" prop="stock">
        <el-input-number v-model="form.stock" :min="0" :precision="0" :step="1" />
      </el-form-item>
      <el-form-item label="上架" prop="status">
        <el-switch v-model="form.status" :active-value="1" :inactive-value="0" />
      </el-form-item>
      <el-form-item label="商品图片" prop="mainImage">
        <div class="img-field">
          <div class="img-row">
            <el-input v-model="form.mainImage" maxlength="255" placeholder="图片 URL，或点右侧上传" />
            <el-button :loading="uploading" @click="pickImage">上传图片</el-button>
            <input ref="fileInput" hidden type="file" accept="image/jpeg,image/png,image/webp" @change="onFileChange" />
          </div>
          <img v-if="previewUrl" :src="previewUrl" alt="预览" class="img-preview" />
          <p class="img-tip">支持 JPG / PNG / WebP，≤ 2 MB</p>
        </div>
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" type="textarea" :rows="3" placeholder="选填" />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :loading="saving" @click="submit">
        {{ isEdit ? '保存' : '新增' }}
      </el-button>
    </template>
  </el-dialog>
</template>

<style scoped>
.img-field { width: 100%; }
.img-row { display: flex; gap: 8px; }
.img-preview { display: block; width: 96px; height: 96px; margin-top: 8px; object-fit: cover; border: 1px solid #eee; border-radius: 6px; }
.img-tip { margin: 6px 0 0; color: #bbb; font-size: 12px; line-height: 1.4; }
</style>
