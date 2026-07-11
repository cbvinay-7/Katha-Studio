import React, { useState } from 'react';
import { View, TextInput, TouchableOpacity, StyleSheet, Text } from 'react-native';

const InputArea = ({ onSendMessage, isLive, onToggleLive }) => {
  const [text, setText] = useState('');

  const handleSend = () => {
    if (text.trim()) {
      onSendMessage(text.trim());
      setText('');
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity 
        style={[styles.liveButton, isLive && styles.liveActive]}
        onPress={onToggleLive}
      >
        <Text style={styles.buttonText}>{isLive ? '⏹️' : '🎙️'}</Text>
      </TouchableOpacity>
      
      <TextInput
        style={styles.input}
        value={text}
        onChangeText={setText}
        placeholder="Type your action..."
        placeholderTextColor="#9ca3af"
        multiline
      />
      
      <TouchableOpacity style={styles.sendButton} onPress={handleSend}>
        <Text style={styles.buttonText}>Send</Text>
      </TouchableOpacity>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    padding: 12,
    backgroundColor: '#1f2937',
    borderTopWidth: 1,
    borderColor: '#374151',
    alignItems: 'center',
  },
  liveButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#374151',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 8,
  },
  liveActive: {
    backgroundColor: '#ef4444',
  },
  input: {
    flex: 1,
    backgroundColor: '#374151',
    color: '#ffffff',
    borderRadius: 20,
    paddingHorizontal: 16,
    paddingVertical: 10,
    maxHeight: 100,
    fontSize: 16,
  },
  sendButton: {
    marginLeft: 8,
    paddingHorizontal: 16,
    paddingVertical: 10,
    backgroundColor: '#10b981',
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
  },
  buttonText: {
    color: '#ffffff',
    fontWeight: '600',
  },
});

export default InputArea;
