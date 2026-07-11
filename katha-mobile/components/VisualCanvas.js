import React from 'react';
import { View, Image, StyleSheet, Dimensions } from 'react-native';

const { width } = Dimensions.get('window');

const VisualCanvas = ({ images }) => {
  if (!images || images.length === 0) return null;

  return (
    <View style={styles.container}>
      {images.map((imgUrl, index) => (
        <Image
          key={index}
          source={{ uri: imgUrl }}
          style={styles.image}
          resizeMode="cover"
        />
      ))}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    height: 200,
    width: '100%',
    backgroundColor: '#111827',
  },
  image: {
    width: width,
    height: 200,
  },
});

export default VisualCanvas;
