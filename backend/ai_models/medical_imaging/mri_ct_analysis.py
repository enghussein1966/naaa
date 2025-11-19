"""
MRI/CT Scan Analysis Module
Tumor detection and segmentation using U-Net and Mask R-CNN
"""

import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import (
    Conv2D, MaxPooling2D, UpSampling2D, concatenate,
    Input, Dropout, BatchNormalization
)
from tensorflow.keras.models import Model
import cv2


class UNetSegmentation:
    """
    U-Net model for medical image segmentation
    Excellent for tumor detection and organ segmentation
    """
    
    def __init__(self, input_shape=(256, 256, 1), num_classes=2):
        """
        Initialize U-Net model
        
        Args:
            input_shape: Input image shape (height, width, channels)
            num_classes: Number of segmentation classes
        """
        self.input_shape = input_shape
        self.num_classes = num_classes
        self.model = self._build_unet()
    
    def _conv_block(self, inputs, filters, dropout_rate=0.3):
        """Convolutional block with batch normalization"""
        conv = Conv2D(filters, (3, 3), activation='relu', padding='same')(inputs)
        conv = BatchNormalization()(conv)
        conv = Conv2D(filters, (3, 3), activation='relu', padding='same')(conv)
        conv = BatchNormalization()(conv)
        
        if dropout_rate > 0:
            conv = Dropout(dropout_rate)(conv)
        
        return conv
    
    def _build_unet(self):
        """Build U-Net architecture"""
        inputs = Input(self.input_shape)
        
        # Encoder (Contracting Path)
        conv1 = self._conv_block(inputs, 64, 0)
        pool1 = MaxPooling2D(pool_size=(2, 2))(conv1)
        
        conv2 = self._conv_block(pool1, 128, 0)
        pool2 = MaxPooling2D(pool_size=(2, 2))(conv2)
        
        conv3 = self._conv_block(pool2, 256, 0.3)
        pool3 = MaxPooling2D(pool_size=(2, 2))(conv3)
        
        conv4 = self._conv_block(pool3, 512, 0.3)
        pool4 = MaxPooling2D(pool_size=(2, 2))(conv4)
        
        # Bottleneck
        conv5 = self._conv_block(pool4, 1024, 0.4)
        
        # Decoder (Expanding Path)
        up6 = UpSampling2D(size=(2, 2))(conv5)
        up6 = concatenate([up6, conv4], axis=3)
        conv6 = self._conv_block(up6, 512, 0.3)
        
        up7 = UpSampling2D(size=(2, 2))(conv6)
        up7 = concatenate([up7, conv3], axis=3)
        conv7 = self._conv_block(up7, 256, 0.3)
        
        up8 = UpSampling2D(size=(2, 2))(conv7)
        up8 = concatenate([up8, conv2], axis=3)
        conv8 = self._conv_block(up8, 128, 0)
        
        up9 = UpSampling2D(size=(2, 2))(conv8)
        up9 = concatenate([up9, conv1], axis=3)
        conv9 = self._conv_block(up9, 64, 0)
        
        # Output layer
        outputs = Conv2D(
            self.num_classes,
            (1, 1),
            activation='softmax' if self.num_classes > 1 else 'sigmoid'
        )(conv9)
        
        model = Model(inputs=inputs, outputs=outputs)
        
        # Compile model
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
            loss='binary_crossentropy' if self.num_classes == 1 else 'categorical_crossentropy',
            metrics=['accuracy', self.dice_coefficient]
        )
        
        return model
    
    @staticmethod
    def dice_coefficient(y_true, y_pred, smooth=1):
        """
        Dice coefficient metric for segmentation quality
        """
        y_true_f = tf.keras.backend.flatten(y_true)
        y_pred_f = tf.keras.backend.flatten(y_pred)
        intersection = tf.keras.backend.sum(y_true_f * y_pred_f)
        return (2. * intersection + smooth) / (
            tf.keras.backend.sum(y_true_f) + 
            tf.keras.backend.sum(y_pred_f) + 
            smooth
        )
    
    def preprocess_scan(self, scan_path):
        """
        Preprocess MRI/CT scan
        
        Args:
            scan_path: Path to the scan image
            
        Returns:
            Preprocessed scan array
        """
        # Load image
        img = cv2.imread(scan_path, cv2.IMREAD_GRAYSCALE)
        
        # Resize
        img = cv2.resize(img, (self.input_shape[0], self.input_shape[1]))
        
        # Normalize to [0, 1]
        img = img / 255.0
        
        # Add channel dimension
        img = np.expand_dims(img, axis=-1)
        
        # Add batch dimension
        img = np.expand_dims(img, axis=0)
        
        return img
    
    def segment(self, scan_path):
        """
        Segment tumor/abnormality from scan
        
        Args:
            scan_path: Path to the scan image
            
        Returns:
            Dictionary with segmentation mask and statistics
        """
        # Preprocess
        img = self.preprocess_scan(scan_path)
        
        # Predict segmentation mask
        mask = self.model.predict(img)[0]
        
        # Post-process mask
        if self.num_classes > 1:
            mask = np.argmax(mask, axis=-1)
        else:
            mask = (mask > 0.5).astype(np.uint8)
        
        # Calculate statistics
        tumor_area = np.sum(mask > 0)
        total_area = mask.shape[0] * mask.shape[1]
        tumor_percentage = (tumor_area / total_area) * 100
        
        # Find bounding box
        contours, _ = cv2.findContours(
            mask.astype(np.uint8),
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        bounding_boxes = []
        if contours:
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                bounding_boxes.append({
                    'x': int(x),
                    'y': int(y),
                    'width': int(w),
                    'height': int(h),
                    'area': int(w * h)
                })
        
        results = {
            'segmentation_mask': mask.tolist(),
            'tumor_detected': tumor_area > 0,
            'tumor_area_pixels': int(tumor_area),
            'tumor_percentage': float(tumor_percentage),
            'bounding_boxes': bounding_boxes,
            'num_regions': len(bounding_boxes)
        }
        
        return results
    
    def train(self, train_data, val_data, epochs=100, callbacks=None):
        """Train the segmentation model"""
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


class BrainTumorAnalyzer:
    """
    Specialized analyzer for brain tumor detection in MRI scans
    """
    
    def __init__(self, weights_path=None):
        """Initialize brain tumor analyzer"""
        self.segmentation_model = UNetSegmentation(
            input_shape=(256, 256, 1),
            num_classes=4  # Background, Necrotic, Edema, Enhancing
        )
        
        if weights_path:
            self.segmentation_model.load_model(weights_path)
        
        self.tumor_types = {
            0: 'Background',
            1: 'Necrotic/Non-enhancing tumor',
            2: 'Edema',
            3: 'Enhancing tumor'
        }
    
    def analyze_brain_mri(self, mri_path):
        """
        Comprehensive brain MRI analysis
        
        Args:
            mri_path: Path to brain MRI scan
            
        Returns:
            Detailed analysis results
        """
        # Segment tumor
        segmentation_results = self.segmentation_model.segment(mri_path)
        
        # Additional analysis
        mask = np.array(segmentation_results['segmentation_mask'])
        
        # Calculate volume for each tumor type
        tumor_volumes = {}
        for tumor_id, tumor_name in self.tumor_types.items():
            volume = np.sum(mask == tumor_id)
            tumor_volumes[tumor_name] = int(volume)
        
        # Determine severity
        total_tumor_volume = sum(
            v for k, v in tumor_volumes.items() 
            if k != 'Background'
        )
        
        if total_tumor_volume == 0:
            severity = 'No tumor detected'
            risk_level = 'Low'
        elif total_tumor_volume < 1000:
            severity = 'Small tumor'
            risk_level = 'Low to Medium'
        elif total_tumor_volume < 5000:
            severity = 'Medium tumor'
            risk_level = 'Medium'
        else:
            severity = 'Large tumor'
            risk_level = 'High'
        
        results = {
            **segmentation_results,
            'tumor_volumes': tumor_volumes,
            'total_tumor_volume': int(total_tumor_volume),
            'severity': severity,
            'risk_level': risk_level,
            'recommendation': self._get_recommendation(risk_level)
        }
        
        return results
    
    def _get_recommendation(self, risk_level):
        """Get medical recommendation based on risk level"""
        recommendations = {
            'Low': 'Regular monitoring recommended. Follow-up scan in 6-12 months.',
            'Low to Medium': 'Closer monitoring recommended. Follow-up scan in 3-6 months. Consult with neurologist.',
            'Medium': 'Immediate consultation with neurosurgeon recommended. Consider treatment options.',
            'High': 'Urgent medical attention required. Immediate consultation with neurosurgeon and oncologist.'
        }
        return recommendations.get(risk_level, 'Consult with medical professional.')
