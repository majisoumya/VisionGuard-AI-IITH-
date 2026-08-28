import { AnalysisResult, BatchAnalysisResponse, AnalysisListResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiService {
  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`;
    try {
      const response = await fetch(url, options);
      if (!response.ok) {
        let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
        try {
          const errData = await response.json();
          if (errData.detail) {
            errorMessage = typeof errData.detail === 'string' ? errData.detail : JSON.stringify(errData.detail);
          }
        } catch {
          // ignore parsing error
        }
        throw new Error(errorMessage);
      }
      return (await response.json()) as T;
    } catch (error: any) {
      console.error(`API Error on ${endpoint}:`, error);
      throw error;
    }
  }

  /**
   * Submits a single image for full quality evaluation and heatmap generation.
   */
  async analyzeImage(file: File): Promise<AnalysisResult> {
    const formData = new FormData();
    formData.append('file', file);

    return this.request<AnalysisResult>('/api/v1/analyze', {
      method: 'POST',
      body: formData,
    });
  }

  /**
   * Submits multiple images for batch analysis with fault tolerance.
   */
  async analyzeBatch(files: File[], generateHeatmaps = true): Promise<BatchAnalysisResponse> {
    const formData = new FormData();
    for (const file of files) {
      formData.append('files', file);
    }

    return this.request<BatchAnalysisResponse>(`/api/v1/analyze/batch?generate_heatmaps=${generateHeatmaps}`, {
      method: 'POST',
      body: formData,
    });
  }

  /**
   * Fetches paginated analysis records with optional quality label filtering.
   */
  async getAnalyses(page = 1, pageSize = 20, qualityLabel?: string): Promise<AnalysisListResponse> {
    const params = new URLSearchParams({
      page: page.toString(),
      page_size: pageSize.toString(),
    });
    if (qualityLabel && qualityLabel !== 'ALL') {
      params.append('quality_label', qualityLabel);
    }

    return this.request<AnalysisListResponse>(`/api/v1/analyses?${params.toString()}`);
  }

  /**
   * Fetches full detail for a specific historical analysis record.
   */
  async getAnalysisById(id: string): Promise<any> {
    return this.request<any>(`/api/v1/analyses/${id}`);
  }

  /**
   * Deletes an analysis entry from the database.
   */
  async deleteAnalysis(id: string): Promise<void> {
    await fetch(`${API_BASE_URL}/api/v1/analyses/${id}`, {
      method: 'DELETE',
    });
  }

  /**
   * Fetches backend application health.
   */
  async getHealth(): Promise<{ status: string; app_name: string; version: string }> {
    return this.request<{ status: string; app_name: string; version: string }>('/health');
  }

  /**
   * Resolves relative media URLs to full backend URLs.
   */
  getMediaUrl(path?: string): string {
    if (!path) return '';
    if (path.startsWith('http')) return path;
    return `${API_BASE_URL}${path.startsWith('/') ? '' : '/'}${path}`;
  }
}

export const api = new ApiService();
