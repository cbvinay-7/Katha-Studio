import React, { useState, useEffect, useRef } from 'react';
import { StyleSheet, View, SafeAreaView, KeyboardAvoidingView, Platform, Text, Animated } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import StoryFeed from './components/StoryFeed';
import VisualCanvas from './components/VisualCanvas';
import InputArea from './components/InputArea';

// Replace with your computer's local IP address if testing on a physical device,
// or use '10.0.2.2' for Android Emulator.
const SERVER_HOST = '192.168.124.25:8000';

export default function App() {
  const [messages, setMessages] = useState([]);
  const [images, setImages] = useState([]);
  const [isLive, setIsLive] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState('Disconnected');
  const [agentPushback, setAgentPushback] = useState(null);
  const wsRef = useRef(null);
  const fadeAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    connectWebSocket();
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  const connectWebSocket = () => {
    // Using localtunnel to bypass Windows Firewall issues on mobile
    const wsUrl = `wss://brave-crews-follow.loca.lt/ws/story`;
    wsRef.current = new WebSocket(wsUrl);

    wsRef.current.onopen = () => {
      setConnectionStatus('Connected');
    };

    wsRef.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      handleIncomingMessage(data);
    };

    wsRef.current.onclose = () => {
      setConnectionStatus('Disconnected. Reconnecting...');
      setTimeout(connectWebSocket, 3000);
    };
    
    wsRef.current.onerror = (e) => {
      console.log('WebSocket Error:', e.message);
    };
  };

  const handleIncomingMessage = (data) => {
    switch (data.type) {
      case 'story_text':
        setMessages((prev) => [...prev, { isUser: false, content: data.content }]);
        break;
      case 'scene_images':
        setImages(data.images);
        break;
      case 'agent_pushback':
        showAgentToast(data.message, data.agentName);
        break;
      case 'story_audio':
        // Not implemented in this basic RN migration yet
        break;
    }
  };

  const showAgentToast = (message, agentName) => {
    setAgentPushback({ message, agentName });
    Animated.timing(fadeAnim, {
      toValue: 1,
      duration: 300,
      useNativeDriver: true,
    }).start();

    setTimeout(() => {
      Animated.timing(fadeAnim, {
        toValue: 0,
        duration: 300,
        useNativeDriver: true,
      }).start(() => setAgentPushback(null));
    }, 5000);
  };

  const sendMessage = (text) => {
    setMessages((prev) => [...prev, { isUser: true, content: text }]);
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'user_input', content: text }));
    }
  };

  const toggleLive = () => {
    // Stub for live audio functionality
    setIsLive(!isLive);
    if (!isLive) {
      showAgentToast("Live audio feature is not yet fully implemented on mobile.", "System");
      setTimeout(() => setIsLive(false), 2000);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      <KeyboardAvoidingView 
        style={styles.container} 
        behavior={Platform.OS === 'ios' ? 'padding' : null}
      >
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Katha Studio</Text>
          <View style={styles.statusContainer}>
            <View style={[styles.statusDot, { backgroundColor: connectionStatus === 'Connected' ? '#10b981' : '#ef4444' }]} />
            <Text style={styles.statusText}>{connectionStatus}</Text>
          </View>
        </View>

        <VisualCanvas images={images} />
        
        <View style={styles.feedContainer}>
          <StoryFeed messages={messages} />
          
          {agentPushback && (
            <Animated.View style={[styles.toast, { opacity: fadeAnim }]}>
              <Text style={styles.toastAgent}>{agentPushback.agentName}</Text>
              <Text style={styles.toastMessage}>{agentPushback.message}</Text>
            </Animated.View>
          )}
        </View>

        <InputArea onSendMessage={sendMessage} isLive={isLive} onToggleLive={toggleLive} />
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#111827',
  },
  header: {
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderBottomWidth: 1,
    borderColor: '#374151',
  },
  headerTitle: {
    color: '#ffffff',
    fontSize: 20,
    fontWeight: 'bold',
  },
  statusContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginRight: 6,
  },
  statusText: {
    color: '#9ca3af',
    fontSize: 12,
  },
  feedContainer: {
    flex: 1,
    position: 'relative',
  },
  toast: {
    position: 'absolute',
    top: 16,
    left: 16,
    right: 16,
    backgroundColor: 'rgba(239, 68, 68, 0.9)',
    padding: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#b91c1c',
  },
  toastAgent: {
    color: '#ffffff',
    fontWeight: 'bold',
    marginBottom: 4,
  },
  toastMessage: {
    color: '#ffffff',
  },
});
