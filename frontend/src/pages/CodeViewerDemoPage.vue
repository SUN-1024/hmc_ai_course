<template>
  <div class="code-viewer-demo">
    <div class="page-header">
      <h1>代码查看器演示</h1>
      <p class="page-description">展示代码查看器组件的功能和用法</p>
    </div>

    <div class="demo-section">
      <h2>Python 代码示例</h2>
      <CodeViewer
        :code="pythonCode"
        fileName="medical_ai_example.py"
        :fileSize="pythonCode.length"
        language="python"
        :show-language-selector="true"
      />
    </div>

    <div class="demo-section">
      <h2>JavaScript 代码示例</h2>
      <CodeViewer
        :code="javascriptCode"
        fileName="data_processing.js"
        :fileSize="javascriptCode.length"
        language="javascript"
      />
    </div>

    <div class="demo-section">
      <h2>HTML 代码示例</h2>
      <CodeViewer
        :code="htmlCode"
        fileName="medical_dashboard.html"
        :fileSize="htmlCode.length"
        language="html"
      />
    </div>

    <div class="demo-section">
      <h2>SQL 查询示例</h2>
      <CodeViewer
        :code="sqlCode"
        fileName="medical_queries.sql"
        :fileSize="sqlCode.length"
        language="sql"
      />
    </div>

    <div class="demo-section">
      <h2>JSON 数据示例</h2>
      <CodeViewer
        :code="jsonCode"
        fileName="patient_data.json"
        :fileSize="jsonCode.length"
        language="json"
      />
    </div>

    <div class="demo-section">
      <h2>空代码示例</h2>
      <CodeViewer
        :code="''"
        fileName="empty_file.txt"
        :fileSize="0"
        language="text"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import CodeViewer from '@/components/CodeViewer.vue'

const pythonCode = ref(`# 医学人工智能实践 - Python 示例代码
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

class MedicalAIAnalyzer:
    """医学数据分析器"""

    def __init__(self, data_path: str):
        self.data_path = data_path
        self.data = None
        self.model = None

    def load_data(self):
        """加载医学数据集"""
        try:
            self.data = pd.read_csv(self.data_path)
            print(f"成功加载数据，共 {len(self.data)} 条记录")
        except Exception as e:
            print(f"数据加载失败: {e}")

    def preprocess_data(self):
        """数据预处理"""
        if self.data is None:
            raise ValueError("请先加载数据")

        # 处理缺失值
        self.data = self.data.dropna()

        # 特征选择
        features = self.data.drop(['diagnosis'], axis=1)
        labels = self.data['diagnosis']

        return features, labels

    def train_model(self, test_size=0.2):
        """训练机器学习模型"""
        features, labels = self.preprocess_data()

        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(
            features, labels, test_size=test_size, random_state=42
        )

        # 训练随机森林模型
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)

        # 模型评估
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        print(f"模型准确率: {accuracy:.4f}")
        print("\n分类报告:")
        print(classification_report(y_test, y_pred))

        return accuracy

# 使用示例
if __name__ == "__main__":
    analyzer = MedicalAIAnalyzer("medical_data.csv")
    analyzer.load_data()
    accuracy = analyzer.train_model()
    print(f"最终模型准确率: {accuracy:.2%}")`)

const javascriptCode = ref(`// 医学数据处理 - JavaScript 示例
class MedicalDataProcessor {
  constructor(data) {
    this.data = data;
    this.processedData = null;
  }

  // 数据清洗方法
  cleanData() {
    console.log('开始数据清洗...');

    // 移除空值
    this.processedData = this.data.filter(record =>
      Object.values(record).every(value => value !== null && value !== undefined)
    );

    // 标准化数值
    this.processedData = this.processedData.map(record => ({
      ...record,
      age: parseInt(record.age),
      bloodPressure: parseFloat(record.bloodPressure),
      heartRate: parseFloat(record.heartRate)
    }));

    console.log('数据清洗完成，剩余 ' + this.processedData.length + ' 条记录');
    return this;
  }

  // 统计分析
  analyzeData() {
    if (!this.processedData) {
      throw new Error('请先清洗数据');
    }

    const stats = {
      totalRecords: this.processedData.length,
      averageAge: this.calculateAverage('age'),
      averageBloodPressure: this.calculateAverage('bloodPressure'),
      conditions: this.countConditions()
    };

    return stats;
  }

  calculateAverage(field) {
    const sum = this.processedData.reduce((acc, record) => acc + record[field], 0);
    return sum / this.processedData.length;
  }

  countConditions() {
    const conditions = {};
    this.processedData.forEach(record => {
      const condition = record.condition;
      conditions[condition] = (conditions[condition] || 0) + 1;
    });
    return conditions;
  }
}

// 使用示例
const sampleData = [
  { name: '张三', age: '45', bloodPressure: '120.5', heartRate: '72', condition: '高血压' },
  { name: '李四', age: '38', bloodPressure: '118.2', heartRate: '68', condition: '正常' },
  { name: '王五', age: '52', bloodPressure: '135.8', heartRate: '76', condition: '高血压' }
];

const processor = new MedicalDataProcessor(sampleData);
const cleanedData = processor.cleanData();
const analysis = cleanedData.analyzeData();

console.log('数据分析结果:', analysis);`)

const htmlCode = ref(`<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>医学人工智能实验室 - 杭州医学院</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', sans-serif;
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }

        .header {
            background: rgba(255, 255, 255, 0.95);
            padding: 2rem;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }

        .course-title {
            color: #2c5aa0;
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }

        .institution {
            color: #6c757d;
            font-size: 1.2rem;
        }

        .dashboard {
            max-width: 1200px;
            margin: 2rem auto;
            padding: 2rem;
            background: white;
            border-radius: 12px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }

        .stat-card {
            background: #f8f9fa;
            padding: 1.5rem;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #2c5aa0;
        }

        .stat-value {
            font-size: 2rem;
            font-weight: bold;
            color: #2c5aa0;
        }

        .stat-label {
            color: #6c757d;
            margin-top: 0.5rem;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1 class="course-title">医学人工智能实践</h1>
        <p class="institution">杭州医学院 信息工程学院实验教学中心</p>
    </div>

    <div class="dashboard">
        <h2>学生数据统计</h2>
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">156</div>
                <div class="stat-label">总学生数</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">89.2%</div>
                <div class="stat-label">平均完成率</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">16</div>
                <div class="stat-label">课程周数</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">4</div>
                <div class="stat-label">学习阶段</div>
            </div>
        </div>

        <h3>课程特色</h3>
        <ul>
            <li>理论与实践相结合的教学模式</li>
            <li>医学与人工智能的交叉学科应用</li>
            <li>16周系统化学习路径</li>
            <li>真实医学数据集分析</li>
        </ul>
    </div>
</body>
</html>`)

const sqlCode = ref(`-- 医学数据库查询示例
-- 创建患者信息表
CREATE TABLE patients (
    patient_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INTEGER CHECK (age > 0 AND age < 120),
    gender CHAR(1) CHECK (gender IN ('M', 'F')),
    admission_date DATE NOT NULL,
    diagnosis VARCHAR(200),
    blood_pressure_systolic INTEGER,
    blood_pressure_diastolic INTEGER,
    heart_rate INTEGER,
    temperature DECIMAL(3,1),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建检查结果表
CREATE TABLE lab_results (
    result_id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(patient_id),
    test_type VARCHAR(100) NOT NULL,
    test_value DECIMAL(10,2),
    unit VARCHAR(20),
    reference_range VARCHAR(50),
    test_date DATE NOT NULL,
    abnormal_flag BOOLEAN DEFAULT FALSE
);

-- 插入示例数据
INSERT INTO patients (name, age, gender, admission_date, diagnosis, blood_pressure_systolic, blood_pressure_diastolic, heart_rate, temperature)
VALUES
    ('张三', 45, 'M', '2024-01-15', '高血压', 145, 95, 78, 36.8),
    ('李四', 62, 'F', '2024-01-16', '糖尿病', 130, 85, 72, 36.5),
    ('王五', 38, 'M', '2024-01-17', '正常体检', 120, 80, 65, 36.6);

-- 查询高血压患者
SELECT
    name,
    age,
    diagnosis,
    blood_pressure_systolic AS systolic,
    blood_pressure_diastolic AS diastolic
FROM patients
WHERE diagnosis LIKE '%高血压%'
ORDER BY age DESC;

-- 统计各年龄段患者数量
SELECT
    CASE
        WHEN age < 30 THEN '30岁以下'
        WHEN age BETWEEN 30 AND 45 THEN '30-45岁'
        WHEN age BETWEEN 46 AND 60 THEN '46-60岁'
        ELSE '60岁以上'
    END AS age_group,
    COUNT(*) AS patient_count,
    ROUND(AVG(blood_pressure_systolic), 1) AS avg_systolic,
    ROUND(AVG(blood_pressure_diastolic), 1) AS avg_diastolic
FROM patients
GROUP BY age_group
ORDER BY MIN(age);

-- 联合查询患者信息和检查结果
SELECT
    p.name,
    p.diagnosis,
    lr.test_type,
    lr.test_value,
    lr.unit,
    lr.abnormal_flag
FROM patients p
JOIN lab_results lr ON p.patient_id = lr.patient_id
WHERE lr.abnormal_flag = TRUE
ORDER BY p.name, lr.test_date;`)

const jsonCode = ref(`{
  "course": {
    "title": "医学人工智能实践",
    "institution": "杭州医学院",
    "department": "信息工程学院实验教学中心",
    "duration": 16,
    "phases": [
      {
        "name": "基础入门",
        "weeks": [1, 2, 3, 4],
        "topics": [
          "人工智能基本概念",
          "Python编程基础",
          "医学数据预处理",
          "数据可视化"
        ]
      },
      {
        "name": "核心概念",
        "weeks": [5, 6, 7, 8],
        "topics": [
          "机器学习算法",
          "神经网络基础",
          "模型评估方法",
          "深度学习框架"
        ]
      },
      {
        "name": "应用实践",
        "weeks": [9, 10, 11, 12],
        "topics": [
          "医学自然语言处理",
          "医学图像分析",
          "大模型应用",
          "提示工程"
        ]
      },
      {
        "name": "综合应用",
        "weeks": [13, 14, 15, 16],
        "topics": [
          "高级数据分析",
          "医工交叉案例",
          "项目实践",
          "课程考核"
        ]
      }
    ]
  },
  "students": {
    "total": 156,
    "distribution": {
      "freshman": 42,
      "sophomore": 58,
      "junior": 36,
      "senior": 20
    },
    "performance": {
      "average_score": 85.6,
      "completion_rate": 89.2,
      "excellent_rate": 32.7
    }
  },
  "assignments": [
    {
      "id": 1,
      "title": "Python基础编程练习",
      "week": 2,
      "due_date": "2025-03-15T23:59:00",
      "max_score": 100,
      "average_score": 87.3,
      "submission_count": 142
    },
    {
      "id": 2,
      "title": "数据预处理任务",
      "week": 3,
      "due_date": "2025-03-22T23:59:00",
      "max_score": 100,
      "average_score": 83.7,
      "submission_count": 138
    }
  ],
  "contact": {
    "teacher": "孙冠群",
    "email": "sun.guanqun@hmc.edu.cn",
    "office": "信息工程学院实验教学中心"
  }
}`)
</script>

<style scoped>
.code-viewer-demo {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 8px;
}

.page-description {
  font-size: 1.1rem;
  color: #7f8c8d;
}

.demo-section {
  margin-bottom: 40px;
}

.demo-section h2 {
  font-size: 1.5rem;
  color: #2c3e50;
  margin-bottom: 16px;
  border-left: 4px solid #2c5aa0;
  padding-left: 12px;
}

@media (max-width: 768px) {
  .code-viewer-demo {
    padding: 16px;
  }

  .page-header h1 {
    font-size: 2rem;
  }
}
</style>