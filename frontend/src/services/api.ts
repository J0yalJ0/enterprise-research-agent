import axios from "axios";
import { CompanyData } from "../types";

const apiClient = axios.create({
  baseURL: "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json"
  },
  timeout: 30000
});

export const apiService = {
  analyzeCompany: async (companyName: string): Promise<CompanyData> => {
    const trimmedName = companyName.trim();
    if (!trimmedName) {
      throw new Error("Company name is required for analysis.");
    }

    const response = await apiClient.post<CompanyData>("/analyze", {
      company: trimmedName
    });

    return response.data;
  },

  generatePdf: async (companyData: CompanyData): Promise<Blob> => {
    const response = await apiClient.post<Blob>(
      "/reports/pdf",
      { companyData },
      { responseType: "blob" }
    );

    return response.data;
  },

  generatePpt: async (companyData: CompanyData): Promise<Blob> => {
    const response = await apiClient.post<Blob>(
      "/reports/ppt",
      { companyData },
      { responseType: "blob" }
    );

    return response.data;
  }
};
