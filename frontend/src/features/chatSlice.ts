import { createSlice } from '@reduxjs/toolkit';
import type { PayloadAction } from '@reduxjs/toolkit';

interface Message {
  id: string;
  sender: 'user' | 'agent';
  text: string;
  timestamp: string;
}

interface ExtractedData {
  hcp_name?: string | null;
  hcp_id?: string | null;
  date?: string | null;
  time?: string | null;
  products_discussed?: string[];
  topics_discussed?: string[];
  sentiment?: string | null;
  samples_distributed?: Array<{ product: string; quantity: number }>;
  materials_shared?: Array<{ name: string; url?: string }>;
  outcomes?: string | null;
  notes?: string | null;
}

interface SavedInteraction {
  interaction_id?: string;
  id?: string;
  hcp_name?: string | null;
  date?: string | null;
  time?: string | null;
  sentiment?: string | null;
  products?: string[];
  topics?: string[];
  samples?: Array<{ product: string; quantity: number }>;
  materials?: Array<{ name: string; url?: string }>;
  follow_ups?: Array<{ task: string; due_date?: string | null; completed: boolean }>;
}

interface ChatState {
  messages: Message[];
  session_id: string | null;
  extracted_data: ExtractedData;
  missing_fields: string[];
  validation_errors: Record<string, string>;
  confirmed: boolean;
  isTyping: boolean;
  summary?: string | null;
  ai_insights: string[];
  saved_interaction: SavedInteraction | null;
  refresh_dashboard: boolean;
}

const initialState: ChatState = {
  messages: [
    {
      id: 'welcome',
      sender: 'agent',
      text: "Hello! I am your AI CRM Assistant. Speak to me naturally to report your doctor interactions (e.g. 'I met with Dr. Sarah Connor today at Cardiology, we discussed CardioShield dosing and she was very positive!'). I will extract and log all required details for you.",
      timestamp: new Date().toLocaleTimeString(),
    }
  ],
  session_id: null,
  extracted_data: {
    hcp_name: null,
    hcp_id: null,
    date: null,
    time: null,
    products_discussed: [],
    topics_discussed: [],
    sentiment: null,
    samples_distributed: [],
    materials_shared: [],
    outcomes: null,
    notes: null,
  },
  missing_fields: [],
  validation_errors: {},
  confirmed: false,
  isTyping: false,
  summary: null,
  ai_insights: [],
  saved_interaction: null,
  refresh_dashboard: false,
};

export const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    addMessage: (state, action: PayloadAction<Omit<Message, 'id' | 'timestamp'>>) => {
      state.messages.push({
        ...action.payload,
        id: String(Date.now()),
        timestamp: new Date().toLocaleTimeString(),
      });
    },
    setAgentState: (
      state,
      action: PayloadAction<{
        session_id: string;
        reply: string;
        extracted_data: ExtractedData;
        missing_fields: string[];
        validation_errors: Record<string, string>;
        confirmed: boolean;
        summary?: string | null;
        ai_insights?: string[];
        saved_interaction?: SavedInteraction | null;
        refresh_dashboard?: boolean;
      }>
    ) => {
      state.session_id = action.payload.session_id;
      state.extracted_data = action.payload.extracted_data;
      state.missing_fields = action.payload.missing_fields;
      state.validation_errors = action.payload.validation_errors;
      state.confirmed = action.payload.confirmed;
      state.summary = action.payload.summary ?? null;
      state.ai_insights = action.payload.ai_insights ?? [];
      state.saved_interaction = action.payload.saved_interaction ?? null;
      state.refresh_dashboard = action.payload.refresh_dashboard ?? false;
      state.messages.push({
        id: String(Date.now()),
        sender: 'agent',
        text: action.payload.reply,
        timestamp: new Date().toLocaleTimeString(),
      });
    },
    setTyping: (state, action: PayloadAction<boolean>) => {
      state.isTyping = action.payload;
    },
    clearChat: (state) => {
      state.messages = [initialState.messages[0]];
      state.session_id = null;
      state.extracted_data = initialState.extracted_data;
      state.missing_fields = [];
      state.validation_errors = {};
      state.confirmed = false;
      state.isTyping = false;
      state.summary = null;
      state.ai_insights = [];
      state.saved_interaction = null;
      state.refresh_dashboard = false;
    },
  },
});

export const { addMessage, setAgentState, setTyping, clearChat } = chatSlice.actions;
export default chatSlice.reducer;
