import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const UploadDataset = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          رفع بيانات
        </Typography>
        <Typography variant="body1" color="text.secondary">
          رفع مجموعة بيانات جديدة
        </Typography>
      </Box>
    </Container>
  );
};

export default UploadDataset;
