import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const Login = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          تسجيل الدخول
        </Typography>
        <Typography variant="body1" color="text.secondary">
          صفحة تسجيل الدخول
        </Typography>
      </Box>
    </Container>
  );
};

export default Login;
