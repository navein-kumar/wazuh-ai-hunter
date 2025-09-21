#!/bin/bash
echo "📊 Wazuh AI Status"
echo "=================="

# Check processes
if pgrep -f "main.py" > /dev/null; then
    echo "✅ Backend API is running"
else
    echo "❌ Backend API is not running"
fi

if pgrep -f "server.py" > /dev/null; then
    echo "✅ Frontend server is running"  
else
    echo "❌ Frontend server is not running"
fi

echo ""
echo "🏥 Health Check:"
if curl -s http://localhost:8001/api/health >/dev/null 2>&1; then
    echo "✅ Backend responding"
else
    echo "❌ Backend not responding"
fi

if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo "✅ Frontend responding"
else
    echo "❌ Frontend not responding"
fi

echo ""
echo "🔗 Access URLs:"
echo "  Frontend: http://localhost:8000"
echo "  Backend:  http://localhost:8001"
