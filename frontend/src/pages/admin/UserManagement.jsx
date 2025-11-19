import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const UserManagement = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          إدارة المستخدمين
        </Typography>
        <Typography variant="body1" color="text.secondary">
          إدارة المستخدمين
        </Typography>
      </Box>
    </Container>
  );
};

export default UserManagement;
