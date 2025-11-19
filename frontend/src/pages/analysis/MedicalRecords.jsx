import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const MedicalRecords = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          السجلات الطبية
        </Typography>
        <Typography variant="body1" color="text.secondary">
          عرض السجلات الطبية
        </Typography>
      </Box>
    </Container>
  );
};

export default MedicalRecords;
