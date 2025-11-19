// Utility functions for managing AI chat history

export interface ChatHistoryItem {
  id: string;
  title: string;
  timestamp: Date;
  preview: string;
  messages: any[]; // We'll store the messages array
}

const CHAT_HISTORY_KEY = 'ai-chat-history';
const MAX_HISTORY_ITEMS = 50;

/**
 * Save a chat session to localStorage
 */
export const saveChatSession = (title: string, messages: any[]): string => {
  try {
    const id = Date.now().toString();
    const timestamp = new Date();
    
    // Create a preview from the first user message
    const firstUserMessage = messages.find(msg => msg.sender === 'user');
    const preview = firstUserMessage ? 
      (firstUserMessage.content.substring(0, 50) + (firstUserMessage.content.length > 50 ? '...' : '')) : 
      'محادثة جديدة';
    
    const historyItem: ChatHistoryItem = {
      id,
      title,
      timestamp,
      preview,
      messages
    };
    
    // Get existing history
    const existingHistory = getChatHistory();
    
    // Add new item to the beginning
    const updatedHistory = [historyItem, ...existingHistory].slice(0, MAX_HISTORY_ITEMS);
    
    // Save to localStorage
    localStorage.setItem(CHAT_HISTORY_KEY, JSON.stringify(updatedHistory));
    
    return id;
  } catch (error) {
    console.error('Error saving chat session:', error);
    return '';
  }
};

/**
 * Load chat history from localStorage
 */
export const getChatHistory = (): ChatHistoryItem[] => {
  try {
    const history = localStorage.getItem(CHAT_HISTORY_KEY);
    return history ? JSON.parse(history) : [];
  } catch (error) {
    console.error('Error loading chat history:', error);
    return [];
  }
};

/**
 * Load a specific chat session by ID
 */
export const loadChatSession = (id: string): ChatHistoryItem | null => {
  try {
    const history = getChatHistory();
    const session = history.find(item => item.id === id);
    return session || null;
  } catch (error) {
    console.error('Error loading chat session:', error);
    return null;
  }
};

/**
 * Delete a chat session by ID
 */
export const deleteChatSession = (id: string): boolean => {
  try {
    const history = getChatHistory();
    const updatedHistory = history.filter(item => item.id !== id);
    localStorage.setItem(CHAT_HISTORY_KEY, JSON.stringify(updatedHistory));
    return true;
  } catch (error) {
    console.error('Error deleting chat session:', error);
    return false;
  }
};

/**
 * Clear all chat history
 */
export const clearChatHistory = (): boolean => {
  try {
    localStorage.removeItem(CHAT_HISTORY_KEY);
    return true;
  } catch (error) {
    console.error('Error clearing chat history:', error);
    return false;
  }
};

/**
 * Generate a title for a chat based on its content
 */
export const generateChatTitle = (messages: any[]): string => {
  // Try to find the first user message
  const firstUserMessage = messages.find(msg => msg.sender === 'user');
  
  if (firstUserMessage && firstUserMessage.content) {
    // Take first 30 characters and add ellipsis if needed
    const content = firstUserMessage.content;
    return content.length > 30 ? content.substring(0, 30) + '...' : content;
  }
  
  // Default title if no user message found
  return 'محادثة ذكاء اصطناعي';
};