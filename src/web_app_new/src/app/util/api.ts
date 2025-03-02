import { fetchData } from './fetchData';

export const uploadVideo = async (file: File, language: string, description: string) => {
    // will need to get userId
    const userId = process.env.USER_ID || '123';

    const formData = new FormData();
    formData.append('file', file);
    formData.append('language', language);
    formData.append('description', description);
    formData.append('userId', userId);

     const result = await fetchData('/api/upload', 
            'POST', formData);

            return result;
}