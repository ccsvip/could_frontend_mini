import axios from 'axios';
import { httpClient } from '../client';

export type ResourceType = 'image' | 'video';
export type ResourceCategory = 'horizontal' | 'vertical' | 'uncategorized';

export type ResourceRecord = {
  id: number;
  name: string;
  resourceType: ResourceType;
  resourceTypeLabel: string;
  category: ResourceCategory;
  categoryLabel: string;
  description: string;
  cloudUrl: string;
  objectKey?: string;
  fileUrl: string;
  fileName: string;
  fileSize: number | null;
  hasFile: boolean;
  thumbnailUrl?: string;
  created_at: string;
  updated_at: string;
};

export type ResourceListResponse = {
  count: number;
  next: string | null;
  previous: string | null;
  results: ResourceRecord[];
};

export type ResourceListQuery = {
  page?: number;
  pageSize?: number;
  category?: ResourceCategory | 'all';
  keyword?: string;
};

export type ResourcePayload = {
  name: string;
  category: ResourceCategory;
  description?: string;
  cloudUrl?: string;
  objectKey?: string;
  file?: File;
  clearFile?: boolean;
};

const buildFormData = (payload: ResourcePayload) => {
  const formData = new FormData();
  formData.append('name', payload.name);
  formData.append('category', payload.category);
  formData.append('description', payload.description || '');
  formData.append('cloudUrl', payload.cloudUrl || '');
  if (payload.objectKey) {
    formData.append('objectKey', payload.objectKey);
  }
  if (payload.file) {
    formData.append('file', payload.file);
  }
  if (payload.clearFile) {
    formData.append('clearFile', 'true');
  }
  return formData;
};

const buildListParams = (query?: ResourceListQuery) => ({
  page: query?.page,
  page_size: query?.pageSize,
  category: query?.category && query.category !== 'all' ? query.category : undefined,
  keyword: query?.keyword || undefined,
});

export const fetchImageResources = async (query?: ResourceListQuery) => {
  const response = await httpClient.get<ResourceListResponse>('/resources/images/', { params: buildListParams(query) });
  return response.data;
};

export const fetchVideoResources = async (query?: ResourceListQuery) => {
  const response = await httpClient.get<ResourceListResponse>('/resources/videos/', { params: buildListParams(query) });
  return response.data;
};

export const createImageResource = async (payload: ResourcePayload) => {
  const response = await httpClient.post<ResourceRecord>('/resources/images/', buildFormData(payload));
  return response.data;
};

export const updateImageResource = async (id: number, payload: ResourcePayload) => {
  const response = await httpClient.patch<ResourceRecord>(`/resources/images/${id}/`, buildFormData(payload));
  return response.data;
};

export const deleteImageResource = async (id: number) => {
  await httpClient.delete(`/resources/images/${id}/`);
};

export const createVideoResource = async (payload: ResourcePayload) => {
  const response = await httpClient.post<ResourceRecord>('/resources/videos/', buildFormData(payload));
  return response.data;
};

export const updateVideoResource = async (id: number, payload: ResourcePayload) => {
  const response = await httpClient.patch<ResourceRecord>(`/resources/videos/${id}/`, buildFormData(payload));
  return response.data;
};

export const deleteVideoResource = async (id: number) => {
  await httpClient.delete(`/resources/videos/${id}/`);
};

// ==================== 视频 MinIO 直传 ====================

export type VideoUploadConfig = {
  enabled: boolean;
  maxSizeBytes: number;
  maxSizeMb: number;
  bucket: string;
  expiresIn: number;
};

export type VideoPresignResponse = {
  uploadUrl: string;
  objectKey: string;
  publicUrl: string;
  bucket: string;
  expiresIn: number;
  maxSizeBytes: number;
  headers: Record<string, string>;
};

/**
 * 拉取当前 MinIO 视频上传约束（不含密钥）。
 * 后端从 DB MinioConfig 单例读取，留空字段回退到 backend/.env。
 */
export const fetchVideoUploadConfig = async () => {
  const response = await httpClient.get<VideoUploadConfig>('/resources/videos/upload-config/');
  return response.data;
};

/**
 * 申请视频直传 PUT 预签名 URL。
 * 服务端会按管理员配置的大小上限做二次校验。
 */
export const presignVideoUpload = async (params: { filename: string; contentType: string; fileSize: number }) => {
  const response = await httpClient.post<VideoPresignResponse>('/resources/videos/presign/', {
    filename: params.filename,
    contentType: params.contentType,
    fileSize: params.fileSize,
  });
  return response.data;
};

/**
 * 把文件 PUT 到 MinIO 预签名 URL。
 * 单独的 axios 实例（不复用 httpClient）：避免 Bearer token 注入到 MinIO + 错误体不是 JSON envelope。
 */
export const uploadFileToPresignedUrl = async (
  uploadUrl: string,
  file: File,
  options: {
    headers?: Record<string, string>;
    onProgress?: (percent: number, loaded: number, total: number) => void;
    signal?: AbortSignal;
  } = {},
) => {
  await axios.put(uploadUrl, file, {
    headers: options.headers,
    timeout: 0, // 大文件可能很久；交给后端预签名 URL 自身的 expires 控制
    signal: options.signal,
    onUploadProgress: (event) => {
      if (!options.onProgress) {
        return;
      }
      const total = event.total ?? file.size;
      const loaded = event.loaded;
      const percent = total > 0 ? Math.min(100, Math.round((loaded / total) * 100)) : 0;
      options.onProgress(percent, loaded, total);
    },
    transformRequest: [(data) => data],
  });
};
