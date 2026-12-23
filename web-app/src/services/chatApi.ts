import { CHATBOT_BASE_URL, httpClient } from './httpClient';
import type { ChatBotResponse } from '../types';

export const chatApi = {
  sendMessage(userId: number, message: string) {
    return httpClient.postJson<ChatBotResponse>(
      'chat',
      { user_id: userId, message },
      { baseUrl: CHATBOT_BASE_URL }
    );
  },
};
