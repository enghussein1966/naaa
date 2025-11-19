import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const ForgotPassword = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          نسيت كلمة المرور
        </Typography>
        <Typography variant="body1" color="text.secondary">
          صفحة استعادة كلمة المرور
        </Typography>
      </Box>
    </Container>
  );
};

export default ForgotPassword;
