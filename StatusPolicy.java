package com.axuan.douyinbackgroundplay;

import java.lang.annotation.Annotation;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;

final class StatusPolicy {
    static Field resolve(Class<?> type) throws ReflectiveOperationException {
        Field found = null;
        for (Field field : type.getDeclaredFields()) {
            if (Modifier.isStatic(field.getModifiers())) continue;
            for (Annotation annotation : field.getDeclaredAnnotations()) {
                if (!annotation.annotationType().getName().equals("com.google.gson.annotations.SerializedName")) continue;
                Method value = annotation.annotationType().getMethod("value");
                if (!"listen_video_status".equals(value.invoke(annotation))) continue;
                if (found != null || (field.getType() != long.class && field.getType() != int.class))
                    throw new IllegalStateException("Ambiguous or unsupported listen_video_status");
                found = field;
            }
        }
        if (found == null) throw new NoSuchFieldException("listen_video_status");
        found.setAccessible(true);
        return found;
    }

    static boolean allow(Field field, Object status) throws IllegalAccessException {
        if (status == null) return false;
        if (field.getType() == long.class) {
            if (field.getLong(status) != 1L) return false;
            field.setLong(status, 0L);
        } else {
            if (field.getInt(status) != 1) return false;
            field.setInt(status, 0);
        }
        return true;
    }
}
