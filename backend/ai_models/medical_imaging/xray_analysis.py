"""
X-ray Analysis Module
Detects diseases like pneumonia, lung cancer, tuberculosis from chest X-rays
"""

import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import ResNet50, EfficientNetB0
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.preprocessing import image
from PIL import Image
import cv2


class XRayAnalyzer:
    """
    Chest X-ray analyzer using CNN models (ResNet50, EfficientNet)
    """
    
    def __init__(self, model_type='resnet50', weights_path=None):
        """
        Initialize the X-ray analyzer
        
        Args:
            model_type: Type of model ('resnet50' or 'efficientnet')
            weights_path: Path to pre-trained weights (optional)
        """
        self.model_type = model_type
        self.input_shape = (224, 224, 3)
        self.classes = [
            'Normal',
            'Pneumonia_Bacterial',
            'Pneumonia_Viral',
            'Tuberculosis',
            'Lung_Cancer',
            'COVID-19'
        ]
        self.model = self._build_model()
        
        if weights_path:
            self.model.load_weights(weights_path)
    
    def _build_model(self):
        """Build the CNN model architecture"""
        if self.model_type == 'resnet50':
            base_model = ResNet50(
                weights='imagenet',
                include_top=False,
                input_shape=self.input_shape
            )
        elif self.model_type == 'efficientnet':
            base_model = EfficientNetB0(
                weights='imagenet',
                include_top=False,
                input_shape=self.input_shape
            )
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
        
        # Freeze base model layers
        for layer in base_model.layers[:-20]:
            layer.trainable = False
        
        # Add custom classification head
        x = base_model.output
        x = GlobalAveragePooling2D()(x)
        x = Dense(512, activation='relu')(x)
        x = Dropout(0.5)(x)
        x = Dense(256, activation='relu')(x)
        x = Dropout(0.3)(x)
        predictions = Dense(len(self.classes), activation='softmax')(x)
        
        model = Model(inputs=base_model.input, outputs=predictions)
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'AUC']
        )
        
        return model
    
    def preprocess_image(self, image_path):
        """
        Preprocess X-ray image for model input
        
        Args:
            image_path: Path to the X-ray image
            
        Returns:
            Preprocessed image array
        """
        # Load image
        img = Image.open(image_path).convert('RGB')
        
        # Resize to model input size
        img = img.resize((self.input_shape[0], self.input_shape[1]))
        
        # Convert to array
        img_array = np.array(img)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        img_array = self._apply_clahe(img_array)
        
        # Normalize
        img_array = img_array / 255.0
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    def _apply_clahe(self, image):
        """Apply CLAHE for contrast enhancement"""
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        # Merge channels
        lab = cv2.merge([l, a, b])
        
        # Convert back to RGB
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        return enhanced
    
    def predict(self, image_path):
        """
        Predict disease from X-ray image
        
        Args:
            image_path: Path to the X-ray image
            
        Returns:
            Dictionary with predictions and confidence scores
        """
        # Preprocess image
        img_array = self.preprocess_image(image_path)
        
        # Make prediction
        predictions = self.model.predict(img_array)[0]
        
        # Get top 3 predictions
        top_indices = np.argsort(predictions)[-3:][::-1]
        
        results = {
            'primary_diagnosis': self.classes[top_indices[0]],
            'confidence': float(predictions[top_indices[0]]),
            'alternative_diagnoses': [
                {
                    'diagnosis': self.classes[idx],
                    'confidence': float(predictions[idx])
                }
                for idx in top_indices[1:]
            ],
            'all_probabilities': {
                self.classes[i]: float(predictions[i])
                for i in range(len(self.classes))
            }
        }
        
        return results
    
    def train(self, train_data, val_data, epochs=50, callbacks=None):
        """
        Train the model on custom dataset
        
        Args:
            train_data: Training data generator
            val_data: Validation data generator
            epochs: Number of training epochs
            callbacks: List of Keras callbacks
        """
        history = self.model.fit(
            train_data,
            validation_data=val_data,
            epochs=epochs,
            callbacks=callbacks
        )
        
        return history
    
    def save_model(self, path):
        """Save model weights"""
        self.model.save_weights(path)
    
    def load_model(self, path):
        """Load model weights"""
        self.model.load_weights(path)


# Example usage and data augmentation
def create_data_generators(train_dir, val_dir, batch_size=32):
    """
    Create data generators with augmentation for training
    
    Args:
        train_dir: Directory containing training images
        val_dir: Directory containing validation images
        batch_size: Batch size for training
        
    Returns:
        Training and validation data generators
    """
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    
    # Training data augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=15,
        width_shift_range=0.1,
        height_shift_range=0.1,
        shear_range=0.1,
        zoom_range=0.1,
        horizontal_flip=True,
        fill_mode='nearest'
    )
    
    # Validation data (no augmentation)
    val_datagen = ImageDataGenerator(rescale=1./255)
    
    train_generator = train_datagen.flow_from_directory(
        train_dir,
        target_size=(224, 224),
        batch_size=batch_size,
        class_mode='categorical'
    )
    
    val_generator = val_datagen.flow_from_directory(
        val_dir,
        target_size=(224, 224),
        batch_size=batch_size,
        class_mode='categorical'
    )
    
    return train_generator, val_generator
