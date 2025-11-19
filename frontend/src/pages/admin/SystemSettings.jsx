import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const SystemSettings = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          إعدادات النظام
        </Typography>
        <Typography variant="body1" color="text.secondary">
          إعدادات النظام
        </Typography>
      </Box>
    </Container>
  );
};

export default SystemSettings;
