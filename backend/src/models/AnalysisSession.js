/**
 * Analysis Session Model
 * Verwaltet Analyse-Sessions in der Datenbank (PostgreSQL via Knex)
 */

import { getDatabase } from '../database/dbKnex.js';
import logger from '../utils/logger.js';

/**
 * Erstelle neue Analysis Session
 */
export async function createSession(userId, metadata = {}) {
  try {
    const db = getDatabase();
    
    // Speichere ALLES in metadata JSON
    const fullMetadata = {
      ...metadata,
      duration: metadata.duration || 0,
      totalFrames: metadata.totalFrames || 0,
      averageConfidence: metadata.averageConfidence || 0
    };
    
    const [session] = await db('analysis_sessions')
      .insert({
        user_id: userId,
        started_at: Math.floor(Date.now() / 1000), // Unix timestamp in seconds
        metadata: JSON.stringify(fullMetadata)
      })
      .returning('*');
    
    logger.info(`Analysis session created: ${session.id} for user ${userId}`);
    
    return {
      id: session.id,
      userId: session.user_id,
      startedAt: session.started_at,
      metadata: typeof session.metadata === 'string' ? JSON.parse(session.metadata) : session.metadata
    };
    
  } catch (error) {
    logger.error('Error creating analysis session:', error);
    throw error;
  }
}

/**
 * Update Session mit Frame-Daten
 */
export async function updateSession(sessionId, frameData) {
  try {
    const db = getDatabase();
    
    // Hole aktuelle Session
    const session = await db('analysis_sessions')
      .where({ id: sessionId })
      .first();
    
    if (!session) {
      throw new Error(`Session ${sessionId} not found`);
    }
    
    // Parse metadata
    let metadata = typeof session.metadata === 'string' 
      ? JSON.parse(session.metadata) 
      : session.metadata || {};
    
    // Füge Frame-Daten hinzu
    if (!metadata.frames) {
      metadata.frames = [];
    }
    metadata.frames.push(frameData);
    
    // Update Session
    await db('analysis_sessions')
      .where({ id: sessionId })
      .update({
        metadata: JSON.stringify(metadata)
      });
    
    logger.debug(`Session ${sessionId} updated with frame data`);
    
    return {
      id: session.id,
      metadata
    };
    
  } catch (error) {
    logger.error('Error updating analysis session:', error);
    throw error;
  }
}

/**
 * Finalisiere Session (setze ended_at)
 */
export async function finalizeSession(sessionId, finalData = {}) {
  try {
    const db = getDatabase();
    
    // Hole aktuelle Session
    const session = await db('analysis_sessions')
      .where({ id: sessionId })
      .first();
    
    if (!session) {
      throw new Error(`Session ${sessionId} not found`);
    }
    
    // Parse existing metadata
    let metadata = typeof session.metadata === 'string' 
      ? JSON.parse(session.metadata) 
      : session.metadata || {};
    
    // Update metadata mit finalen Daten
    metadata = {
      ...metadata,
      ...finalData,
      duration: finalData.duration || metadata.duration || 0,
      totalFrames: finalData.totalFrames || metadata.totalFrames || 0,
      averageConfidence: finalData.averageConfidence || metadata.averageConfidence || 0
    };
    
    const [updatedSession] = await db('analysis_sessions')
      .where({ id: sessionId })
      .update({
        ended_at: Math.floor(Date.now() / 1000), // Unix timestamp in seconds
        metadata: JSON.stringify(metadata)
      })
      .returning('*');
    
    logger.info(`Session ${sessionId} finalized`);
    
    return updatedSession;
    
  } catch (error) {
    logger.error('Error finalizing analysis session:', error);
    throw error;
  }
}

/**
 * Hole User Sessions (mit Pagination)
 */
export async function getUserSessions(userId, limit = 10, offset = 0) {
  try {
    const db = getDatabase();
    
    const sessions = await db('analysis_sessions')
      .where({ user_id: userId })
      .orderBy('started_at', 'desc')
      .limit(limit)
      .offset(offset);
    
    logger.debug(`Retrieved ${sessions.length} sessions for user ${userId}`);
    
    return sessions.map(session => {
      const metadata = typeof session.metadata === 'string' 
        ? JSON.parse(session.metadata) 
        : session.metadata || {};
      
      return {
        id: session.id,
        userId: session.user_id,
        startedAt: session.started_at,
        endedAt: session.ended_at,
        createdAt: session.started_at, // Use started_at as createdAt
        duration: metadata.duration || 0,
        totalFrames: metadata.totalFrames || 0,
        averageConfidence: metadata.averageConfidence || 0,
        metadata: metadata
      };
    });
    
  } catch (error) {
    logger.error('Error getting user sessions:', error);
    throw error;
  }
}

/**
 * Hole einzelne Session
 */
export async function getSession(sessionId) {
  try {
    const db = getDatabase();
    
    const session = await db('analysis_sessions')
      .where({ id: sessionId })
      .first();
    
    if (!session) {
      return null;
    }
    
    const metadata = typeof session.metadata === 'string' 
      ? JSON.parse(session.metadata) 
      : session.metadata || {};
    
    return {
      id: session.id,
      userId: session.user_id,
      startedAt: session.started_at,
      endedAt: session.ended_at,
      createdAt: session.started_at, // Use started_at as createdAt
      duration: metadata.duration || 0,
      totalFrames: metadata.totalFrames || 0,
      averageConfidence: metadata.averageConfidence || 0,
      metadata: metadata
    };
    
  } catch (error) {
    logger.error('Error getting session:', error);
    throw error;
  }
}
