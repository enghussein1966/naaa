// Utility functions for sharing AI chat conversations with doctors

export interface SharedChat {
  id: string;
  title: string;
  messages: any[];
  patientName: string;
  patientId: string;
  createdAt: Date;
  expiresAt: Date;
  shareToken: string;
}

/**
 * Generate a shareable link for a chat conversation
 */
export const generateShareableLink = (chatId: string, token: string): string => {
  const baseUrl = window.location.origin;
  return `${baseUrl}/shared-chat/${chatId}?token=${token}`;
};

/**
 * Create a shareable chat version
 */
export const createSharedChat = (
  messages: any[], 
  patientName: string,
  patientId: string,
  title: string = 'محادثة ذكاء اصطناعي طبي'
): SharedChat => {
  const id = `shared-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  const shareToken = Math.random().toString(36).substring(2, 15) + 
                     Math.random().toString(36).substring(2, 15);
  
  // Set expiration to 7 days from now
  const createdAt = new Date();
  const expiresAt = new Date();
  expiresAt.setDate(createdAt.getDate() + 7);
  
  return {
    id,
    title,
    messages,
    patientName,
    patientId,
    createdAt,
    expiresAt,
    shareToken
  };
};

/**
 * Save shared chat to localStorage (in a real app, this would be saved to a database)
 */
export const saveSharedChat = (sharedChat: SharedChat): boolean => {
  try {
    // In a real application, this would be sent to a server
    // For this demo, we'll use localStorage
    const existing = localStorage.getItem('shared-chats');
    const sharedChats = existing ? JSON.parse(existing) : {};
    
    sharedChats[sharedChat.id] = sharedChat;
    localStorage.setItem('shared-chats', JSON.stringify(sharedChats));
    
    return true;
  } catch (error) {
    console.error('Error saving shared chat:', error);
    return false;
  }
};

/**
 * Load shared chat from localStorage
 */
export const loadSharedChat = (id: string, token: string): SharedChat | null => {
  try {
    const existing = localStorage.getItem('shared-chats');
    const sharedChats = existing ? JSON.parse(existing) : {};
    
    const sharedChat = sharedChats[id];
    
    if (!sharedChat) {
      return null;
    }
    
    // Check if token matches
    if (sharedChat.shareToken !== token) {
      throw new Error('Invalid token');
    }
    
    // Check if expired
    if (new Date(sharedChat.expiresAt) < new Date()) {
      throw new Error('Chat link has expired');
    }
    
    return sharedChat;
  } catch (error) {
    console.error('Error loading shared chat:', error);
    return null;
  }
};

/**
 * Get doctor's shared chats
 */
export const getDoctorSharedChats = (doctorId: string): SharedChat[] => {
  try {
    // In a real application, this would fetch from a database
    // For this demo, we'll simulate by returning empty array
    // since we don't have doctor authentication in this demo
    return [];
  } catch (error) {
    console.error('Error fetching doctor shared chats:', error);
    return [];
  }
};

/**
 * Format date for display
 */
export const formatDateTime = (date: Date): string => {
  return date.toLocaleString('ar-IQ', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

/**
 * Check if chat is expired
 */
export const isChatExpired = (expiresAt: Date): boolean => {
  return new Date(expiresAt) < new Date();
};