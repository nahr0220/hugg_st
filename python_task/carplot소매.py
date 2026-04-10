import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
import tensorflow as tf
import pymysql

con = {
	"host": "117.52.74.158",
	"user": "AP_MSS",
	"password": "ap20190324$!",
	"database": "AP_MSS",
	"port": "3306"
}

qurey = '''SELECT

'''