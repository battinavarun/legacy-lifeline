"""
utils.py - Helper functions for Legacy Lifeline
Handles file storage in Amazon S3
"""

import boto3
import uuid
import os
from datetime import datetime


# ─────────────────────────────────────────────
# S3 STORAGE FUNCTIONS
# Amazon S3 is like Google Drive for AWS - stores our files
# ─────────────────────────────────────────────

S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "legacy-lifeline-storage")


def create_s3_bucket_if_not_exists():
    """
    Create an S3 bucket to store uploaded and converted files.
    Think of this as creating a folder in the cloud.
    """
    s3 = boto3.client("s3", region_name="ap-south-1")
    
    try:
        s3.head_bucket(Bucket=S3_BUCKET_NAME)
        print(f"✅ Bucket '{S3_BUCKET_NAME}' already exists")
    except Exception:
        try:
            s3.create_bucket(
                Bucket=S3_BUCKET_NAME,
                CreateBucketConfiguration={"LocationConstraint": "ap-south-1"}
            )
            print(f"✅ Created bucket '{S3_BUCKET_NAME}'")
        except Exception as e:
            print(f"⚠️ Could not create bucket: {e}")


def upload_file_to_s3(content: str, filename: str, folder: str = "uploads") -> str:
    """
    Save a file to Amazon S3 cloud storage.
    Returns the S3 URL of the saved file.
    
    Args:
        content: The text content to save
        filename: What to name the file
        folder: Which folder in S3 (uploads or outputs)
    
    Returns:
        S3 key (path) where file is stored
    """
    s3 = boto3.client("s3", region_name="ap-south-1")
    
    # Create a unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    s3_key = f"{folder}/{timestamp}_{unique_id}_{filename}"
    
    try:
        s3.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=s3_key,
            Body=content.encode("utf-8"),
            ContentType="text/plain"
        )
        print(f"✅ File saved to S3: {s3_key}")
        return s3_key
    except Exception as e:
        print(f"⚠️ S3 upload failed: {e}")
        return ""


def download_file_from_s3(s3_key: str) -> str:
    """
    Download a file from Amazon S3.
    
    Args:
        s3_key: The S3 path of the file
    
    Returns:
        The file content as a string
    """
    s3 = boto3.client("s3", region_name="ap-south-1")
    
    try:
        response = s3.get_object(Bucket=S3_BUCKET_NAME, Key=s3_key)
        return response["Body"].read().decode("utf-8")
    except Exception as e:
        print(f"⚠️ S3 download failed: {e}")
        return ""


def list_conversions_from_s3() -> list:
    """
    List all previous conversions stored in S3.
    Returns a list of file names.
    """
    s3 = boto3.client("s3", region_name="ap-south-1")
    
    try:
        response = s3.list_objects_v2(
            Bucket=S3_BUCKET_NAME,
            Prefix="outputs/"
        )
        files = []
        if "Contents" in response:
            for obj in response["Contents"]:
                files.append({
                    "key": obj["Key"],
                    "size": obj["Size"],
                    "date": obj["LastModified"].strftime("%Y-%m-%d %H:%M")
                })
        return files
    except Exception as e:
        print(f"⚠️ Could not list S3 files: {e}")
        return []


# ─────────────────────────────────────────────
# CODE ANALYSIS HELPERS
# ─────────────────────────────────────────────

def detect_language(code: str) -> str:
    """
    Try to auto-detect if code is C, C++, or Java.
    Looks for clues like #include, class, public static void main, etc.
    """
    code_lower = code.lower()
    
    if "public static void main" in code or "system.out.println" in code_lower:
        return "Java"
    elif "#include <iostream>" in code or "cout" in code or "::" in code:
        return "C++"
    elif "#include" in code or "printf" in code or "scanf" in code:
        return "C"
    else:
        return "Unknown"


def count_lines(code: str) -> int:
    """Count the number of lines in the code."""
    return len(code.strip().split("\n"))


def estimate_conversion_time(code: str) -> str:
    """
    Estimate how long the AI conversion will take.
    More lines = more time needed.
    """
    lines = count_lines(code)
    
    if lines < 50:
        return "~10-15 seconds"
    elif lines < 200:
        return "~20-30 seconds"
    elif lines < 500:
        return "~45-60 seconds"
    else:
        return "~1-2 minutes"


def get_sample_codes() -> dict:
    """
    Return sample legacy code examples for testing/demo purposes.
    Great for the demo video!
    """
    return {
        "C - Fibonacci": """#include <stdio.h>

int fibonacci(int n) {
    if (n <= 1) return n;
    return fibonacci(n-1) + fibonacci(n-2);
}

int main() {
    int i;
    for (i = 0; i < 10; i++) {
        printf("%d ", fibonacci(i));
    }
    printf("\\n");
    return 0;
}""",
        
        "C++ - Bubble Sort": """#include <iostream>
#include <vector>
using namespace std;

void bubbleSort(vector<int>& arr) {
    int n = arr.size();
    for (int i = 0; i < n-1; i++) {
        for (int j = 0; j < n-i-1; j++) {
            if (arr[j] > arr[j+1]) {
                int temp = arr[j];
                arr[j] = arr[j+1];
                arr[j+1] = temp;
            }
        }
    }
}

int main() {
    vector<int> arr = {64, 34, 25, 12, 22, 11, 90};
    bubbleSort(arr);
    for (int x : arr)
        cout << x << " ";
    cout << endl;
    return 0;
}""",
        
        "Java - Student Grade Calculator": """import java.util.ArrayList;
import java.util.List;

public class GradeCalculator {
    private List<Integer> grades = new ArrayList<>();
    
    public void addGrade(int grade) {
        grades.add(grade);
    }
    
    public double calculateAverage() {
        int sum = 0;
        for (int grade : grades) {
            sum += grade;
        }
        return (double) sum / grades.size();
    }
    
    public String getLetterGrade() {
        double avg = calculateAverage();
        if (avg >= 90) return "A";
        else if (avg >= 80) return "B";
        else if (avg >= 70) return "C";
        else if (avg >= 60) return "D";
        else return "F";
    }
    
    public static void main(String[] args) {
        GradeCalculator calc = new GradeCalculator();
        calc.addGrade(85);
        calc.addGrade(92);
        calc.addGrade(78);
        calc.addGrade(95);
        System.out.println("Average: " + calc.calculateAverage());
        System.out.println("Grade: " + calc.getLetterGrade());
    }
}"""
    }