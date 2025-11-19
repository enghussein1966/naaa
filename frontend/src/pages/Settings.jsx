import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const Settings = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          الإعدادات
        </Typography>
        <Typography variant="body1" color="text.secondary">
          صفحة الإعدادات
        </Typography>
      </Box>
    </Container>
  );
};

export default Settings;
